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