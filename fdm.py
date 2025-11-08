import math

from typing import Callable

from utils import (
    calculate_mae,
    estimate_amplitude,
)


def nrz_l(data: list[int],
          symbol_duration: float,
          num_symbols: int,
          ) -> Callable[[float], float]:
    """
        Args:
            data: 0 혹은 1의 리스트
            symbol_duration: 심볼이 유지되는 시간 (s)
            num_symbols: 심볼의 수 (len(data)와 같음)

        Returns:
            digital_signal_function: 디지털 신호 함수 (t -> 신호값)
    """

    bits = list(data[:num_symbols])

    def digital_signal_function(t: float) -> float:
        # Polar NRZ-L: 1 -> +1, 0 -> -1
        if num_symbols <= 0:
            return -1.0
        if t < 0.0:
            idx = 0
        else:
            idx = int(t // symbol_duration)
            if idx >= num_symbols:
                idx = num_symbols - 1
        b = bits[idx] if idx < len(bits) else 0
        return 1.0 if b == 1 else -1.0

    return digital_signal_function


def mod_bpsk(digital_signal_function: Callable[[float], float],
             symbol_duration: float,
             frequency: float,
             ) -> Callable[[float], float]:
    """
        Args:
            digital_signal_function: 디지털 신호 함수 (t -> 신호값)
            symbol_duration: 심볼이 유지되는 시간 (s)
            frequency: 주파수 (Hz)

        Returns:
            analog_signal_function: 아날로그 신호 함수 (t -> 신호값)
    """

    def analog_signal_function(t: float) -> float:
        # Multiply by carrier; phase flips by NRZ level (±1)
        return digital_signal_function(t) * math.sin(2.0 * math.pi * frequency * t)

    return analog_signal_function


def demod_bpsk(analog_signal_function: Callable[[float], float],
               symbol_duration: float,
               num_symbols: int,
               frequency: float,
               num_samples_per_symbol: int = 500,
               ) -> list[int]:
    """
        Args:
            signal_function: 신호 함수 (t -> 신호값)
            symbol_duration: 심볼이 유지되는 시간 (s)
            num_symbols: 심볼의 수
            frequency: 주파수 (Hz)
            num_samples_per_symbol: 심볼당 샘플링 수

        Returns:
            data: 0 혹은 1의 리스트
    """
    data = []
    T = symbol_duration
    N = num_samples_per_symbol
    dt = T / N

    for k in range(num_symbols):
        t0 = k * T
        acc = 0.0
        # Correlate with carrier over the symbol
        for i in range(N):
            t = t0 + (i + 0.5) * dt
            acc += analog_signal_function(t) * math.sin(2.0 * math.pi * frequency * t)
        data.append(1 if acc >= 0.0 else 0)
    return data


def mux_fdm(analog_signal_functions: list[Callable[[float], float]],
            ) -> Callable[[float], float]:
    """
        Args:
            analog_signal_functions: 신호 함수의 리스트 (각각 t -> 신호값)

        Returns:
            composite_signal_function: 복합 신호 함수 (t -> 신호값)
    """

    def composite_signal_function(t: float) -> float:
        # Sum of all channel signals
        s = 0.0
        for fn in analog_signal_functions:
            s += fn(t)
        return s

    return composite_signal_function


def demux_fdm(composite_signal_function: Callable[[float], float],
              symbol_duration: float,
              num_symbols: int,
              frequencies: list[float],
              num_samples_per_symbol: int = 500,
              ) -> list[list[int]]:
    """
        Args:
            composite_signal_function: 복합 신호 함수 (t -> 신호값)
            symbol_duration: 심볼이 유지되는 시간 (s)
            num_symbols: 심볼의 수
            frequencies: 주파수의 리스트
            num_samples_per_symbol: 심볼당 샘플링 수

        Returns:
            datas: (0 혹은 1의 리스트)의 리스트
    """
    datas: list[list[int]] = []
    for f in frequencies:
        bits = demod_bpsk(
            analog_signal_function=composite_signal_function,
            symbol_duration=symbol_duration,
            num_symbols=num_symbols,
            frequency=float(f),
            num_samples_per_symbol=num_samples_per_symbol,
        )
        datas.append(bits)
    return datas


def find_frequencies(composite_signal_function: Callable[[float], float],
                     symbol_duration: float,
                     num_symbols: int,
                     num_samples_per_symbol: int = 500,
                     ) -> list[float]:
    """
        Args:
            composite_signal_function: 복합 신호 함수 (t -> 신호값)
            symbol_duration: 심볼이 유지되는 시간 (s)
            num_symbols: 심볼의 수
            num_samples_per_symbol: 심볼당 샘플링 수

        Returns:
            frequencies: 주파수의 리스트 (오름차순)
    """
    
    total_samples = num_symbols * num_samples_per_symbol
    total_time = symbol_duration * num_symbols
    if total_samples <= 0 or total_time <= 0:
        return []

    dt = total_time / total_samples
    # Pre-sample once for efficiency
    ts = [(i + 0.5) * dt for i in range(total_samples)]
    xs = [composite_signal_function(t) for t in ts]

    def score(freq: int) -> float:
        acc = 0.0
        w = 2.0 * math.pi * freq
        for t, x in zip(ts, xs):
            acc += x * math.sin(w * t)
        return abs(acc)

    # Search integer frequencies in [1, 399]
    scores = {f: score(f) for f in range(1, 400)}
    if not scores:
        return []

    max_val = max(scores.values())
    if max_val <= 0.0:
        return []

    threshold = max_val * 0.60
    # Pick up to 2 peaks above threshold
    picked = [f for f, v in sorted(scores.items(), key=lambda kv: kv[1], reverse=True) if v >= threshold][:2]
    return sorted(float(int(f)) for f in picked)
