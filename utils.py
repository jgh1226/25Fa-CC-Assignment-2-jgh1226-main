from typing import Callable

from pathlib import Path
from PIL import (  # type: ignore
    Image,
    ImageDraw,
)


def estimate_amplitude(signal_function: Callable[[float], float],
                       total_time: float,
                       num_samples: int,
                       ) -> float:
    amplitude = 0.0
    for i in range(num_samples + 1):
        t = i * total_time / num_samples
        signal = signal_function(t)
        amplitude = max(amplitude, abs(signal))
    return amplitude


def calculate_mae(signal_function_1: Callable[[float], float],
                  signal_function_2: Callable[[float], float],
                  total_time: float,
                  num_samples: int,
                  ) -> float:
    mae = 0.0
    for i in range(num_samples + 1):
        t = i * total_time / num_samples
        mae += abs(signal_function_1(t) - signal_function_2(t))
    return mae / num_samples


def plot_signal_function(signal_function: Callable[[float], float],
                         amplitude: float,
                         num_samples: int,
                         total_time: float,
                         save_path: Path,
                         ):

    # 이미지 설정
    width = 800  # 그림 가로
    height = 400  # 그림 세로
    margin = 20  # 여백
    plot_width = width - 2 * margin
    plot_height = height - 2 * margin

    # 이미지 생성
    image = Image.new(
        'RGB',
        (width, height),
        'white',
    )
    draw = ImageDraw.Draw(image)

    # 축 그리기
    # x축 (중심선)
    draw.line((
        margin, height // 2,
        width - margin, height // 2,
    ), fill='black')

    # y축 (중심선)
    draw.line((
        margin, margin,
        margin, height - margin,
    ), fill='black')

    # 그래프 그리기
    dt = total_time / num_samples

    x_prev = 0.0
    y_prev = signal_function(x_prev)

    for i in range(1, num_samples + 1):

        x_next = x_prev + dt
        y_next = signal_function(x_next)

        # 좌표 변환: 시간 -> 픽셀 x좌표
        x_1 = margin + int(x_prev * plot_width / total_time)
        x_2 = margin + int(x_next * plot_width / total_time)

        # 좌표 변환: 신호값 -> 픽셀 y좌표 (중심선 기준, 왼쪽 위부터 시작)
        y_1 = height // 2 - int(y_prev * plot_height / (2 * amplitude))
        y_2 = height // 2 - int(y_next * plot_height / (2 * amplitude))

        # 선 그리기
        draw.line((
            x_1, y_1,
            x_2, y_1,
        ), fill='blue', width=2)
        draw.line((
            x_2, y_1,
            x_2, y_2,
        ), fill='blue', width=2)

        x_prev = x_next
        y_prev = y_next

    # 저장
    image.save(save_path)
