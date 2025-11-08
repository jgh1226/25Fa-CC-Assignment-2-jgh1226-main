[![Review Assignment Due Date](https://classroom.github.com/assets/deadline-readme-button-22041afd0340ce965d47ae6ef1cefeee28c7c493a6346c4f15d667ab976d596c.svg)](https://classroom.github.com/a/wZHRk2NS)
# [25Fa] CC / Assignment 2

![FDM](figure.png)

## 문제

0과 1로 이뤄진 데이터를 극형 NRZ-L 방식으로 디지털 신호로 바꾸고, 이를 BPSK를 사용해서 아날로그 신호로 바꾸고, 두개 이상의 아날로그 신호를 FDM으로 다중화해주는 `fdm.py` 코드를 완성하시오.

BPSK의 반송파는 $\sin 2 \pi f t$를 사용하고, 위상차는 $\pi$를 사용한다.

그리고 이 구현체를 활용하여, 주어진 BPSK 기반의 복합 아날로그 신호에서 주파수를 모를때, 주파수를 알아내는 `find_frequencies` 함수를 완성하시오.

모든 경우에서 주파수들은 서로 직교하게끔 주어진다고 가정한다. 또한, $T$에 해당하는 `symbol_duration`은 주어지며, 시간 동기화는 항상 정확하게 이뤄진다고 가정한다. 따라서 만약 데이터의 길이가 $n$이라면, 전체 신호의 길이는 반드시 $nT$가 된다.

`TODO`가 적혀있는 부분 외에도 자유롭게 수정 가능하지만, 구현 대상인 함수들의 파라미터를 변경 할 경우, 채점이 제대로 이뤄지지 않을 수 있음.

## 세부 과제

1. [20pt] 코드 제출

    * 기본 점수
    * 뭐라도 commit 할 것

2. [60pt] 함수 구현

    * GitHub Classroom의 자동 채점 점수 기준, 비율로 환산 (총 15개의 테스트 케이스)
    * [8pt] `nrz_l` 함수 구현
    * [8pt] `mod_bpsk` 함수 구현
    * [8pt] `demod_bpsk` 함수 구현
    * [8pt] `mux_fdm` 함수 구현
    * [8pt] `demux_fdm` 함수 구현
    * [20pt] `find_frequencies` 함수 구현

3. [20pt] LaTeX 형식으로 보고서 작성

    * LaTeX 형식의 보고서는 e-Campus의 강의자료실 매뉴얼 참고
    * 전체적인 내용을 종합하여 채점
    * 보고서는 가능한 생성형 AI의 도움을 받지 말것 (간략하게만 작성)
    * 주파수를 찾기 위한 방법에 대해 기술
    * 노이즈가 있는 경우에도 올바른 주파수를 찾기 위한 방법에 대해 기술
    * `utils.py`의 `plot_signal_function` 함수를 활용하여 **반드시 아래 그림들을 첨부할것** (누락시 감점):
        1. 적당한 데이터를 NRZ-L로 변조한 디지털 신호 시각화 그림
        2. 그것을 BPSK로 변조한 아날로그 신호 시각화 그림
        3. 그리고 두개 이상의 데이터를 FDM으로 다중화한 복합 아날로그 신호 시각화 그림
    * **1페이지 제한** (초과시 감점), PDF 파일만 e-Campus에 제출

## 세부 사항

* `data`는 항상 0과 1로만 이뤄진 list고, 최대 길이(`num_symbols`)는 100이다 (단, `find_frequencies` 테스트에서는 최대 5짜리만 들어온다).
* `num_samples_per_symbol`은 500으로 고정된 값이 들어오며, 이산 적분 등을 계산하기 위해 사용된다. 효율을 위해 이보다 작은 값을 쓸 경우, 채점에서 불리할 수 있다.
* `symbol_duration`의 단위는 초(s)고, 범위는 0.005 이상 5.0 미만이다.
* `frequency`의 단위는 헤르츠(Hz)고, `find_frequencies`의 경우를 포함하여, 1 이상 400 미만의 정수라고 가정한다.
* 채널은 최대 2개만 있다고 가정하고, 항상 동일한 길이의 데이터가 들어온다.
* `find_frequencies` 테스트 중 마지막 케이스에서는 주어지는 signal function에 알 수 없는 노이즈가 섞여있다 (단, 주파수 분해는 가능한 수준이라고 가정).
* 그 외 디테일은 코드 분석을 통해 알아낼 것.

## 채점 환경

* 채점 컨테이너: `ubuntu:latest`
* 사용 가능 Python 라이브러리: `Pillow`

## 예시

### 사용 예시

```python
from fdm import (
    nrz_l,
    mod_bpsk,
    demod_bpsk,
    mux_fdm,
    demux_fdm,
    find_frequencies,
)

num_samples_per_symbol = 500

data_1 = [0, 1, 0, 1, 1]
data_2 = [1, 0, 1, 0, 0]
symbol_duration = 0.5
frequency_1 = 4
frequency_2 = 8
num_symbols = len(data_1)

# [데이터 1] NRZ-L + BPSK
digital_signal_function_1 = nrz_l(
    data=data_1,
    symbol_duration=symbol_duration,
    num_symbols=num_symbols,
)
analog_signal_function_1 = mod_bpsk(
    digital_signal_function=digital_signal_function_1,
    symbol_duration=symbol_duration,
    frequency=frequency_1,
)
data_1_restored = demod_bpsk(
    analog_signal_function=analog_signal_function_1,
    symbol_duration=symbol_duration,
    num_symbols=num_symbols,
    frequency=frequency_1,
)
print(data_1_restored)

# [데이터 2] NRZ-L + BPSK
digital_signal_function_2 = nrz_l(
    data=data_2,
    symbol_duration=symbol_duration,
    num_symbols=num_symbols,
)
analog_signal_function_2 = mod_bpsk(
    digital_signal_function=digital_signal_function_2,
    symbol_duration=symbol_duration,
    frequency=frequency_2,
)
data_2_restored = demod_bpsk(
    analog_signal_function=analog_signal_function_2,
    symbol_duration=symbol_duration,
    num_symbols=num_symbols,
    frequency=frequency_2,
)
print(data_2_restored)

# FDM
analog_signal_functions = [
    analog_signal_function_1,
    analog_signal_function_2,
]
composite_signal_function = mux_fdm(
    analog_signal_functions=analog_signal_functions,
)
datas = demux_fdm(
    composite_signal_function=composite_signal_function,
    symbol_duration=symbol_duration,
    num_symbols=num_symbols,
    frequencies=[frequency_1, frequency_2],
    num_samples_per_symbol=num_samples_per_symbol,
)
print(datas)

# 주파수 찾기
frequencies = find_frequencies(
    composite_signal_function=composite_signal_function,
    symbol_duration=symbol_duration,
    num_symbols=num_symbols,
    num_samples_per_symbol=num_samples_per_symbol,
)
print(frequencies)
```

### 출력 예시

```text
[0, 1, 0, 1, 1]
[1, 0, 1, 0, 0]
[[0, 1, 0, 1, 1], [1, 0, 1, 0, 0]]
[4, 8]
```

## 제한

* 시간 제한: 5초
