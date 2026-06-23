import numpy as np


def flatten_sbox(sbox):
    return np.array(sbox).flatten()


def parity(x):
    return bin(x).count("1") % 2


def count_bits(x):
    return bin(x).count("1")


# =========================
# SAC
# =========================

def calculate_sac(sbox):
    sbox = flatten_sbox(sbox)

    total_changes = 0
    total_bits = 0

    for x in range(256):
        for bit in range(8):
            flipped_x = x ^ (1 << bit)

            y1 = sbox[x]
            y2 = sbox[flipped_x]

            diff = y1 ^ y2

            total_changes += count_bits(diff)
            total_bits += 8

    return total_changes / total_bits


# =========================
# DAP
# =========================

def calculate_dap(sbox):
    sbox = flatten_sbox(sbox)

    ddt = np.zeros((256, 256), dtype=int)

    for dx in range(256):
        for x in range(256):
            dy = sbox[x] ^ sbox[x ^ dx]
            ddt[dx][dy] += 1

    max_val = np.max(ddt[1:, :])
    dap = max_val / 256

    return dap


# =========================
# LAP
# =========================

def calculate_lap(sbox):
    sbox = flatten_sbox(sbox)

    max_bias = 0

    for a in range(1, 256):
        for b in range(1, 256):
            count = 0

            for x in range(256):
                ax = parity(a & x)
                bs = parity(b & sbox[x])

                if ax == bs:
                    count += 1

            bias = abs(count - 128)

            if bias > max_bias:
                max_bias = bias

    lap = max_bias / 256

    return lap


# =========================
# NL
# =========================

def boolean_function_from_sbox(sbox, bit_position):
    sbox = flatten_sbox(sbox)

    return np.array([
        (value >> bit_position) & 1
        for value in sbox
    ])


def walsh_hadamard_transform(boolean_function):
    walsh = np.array([
        1 if bit == 0 else -1
        for bit in boolean_function
    ], dtype=int)

    h = 1
    n = len(walsh)

    while h < n:
        for i in range(0, n, h * 2):
            for j in range(i, i + h):
                x = walsh[j]
                y = walsh[j + h]

                walsh[j] = x + y
                walsh[j + h] = x - y

        h *= 2

    return walsh


def calculate_nl(sbox):
    nl_values = []

    for bit in range(8):
        boolean_function = boolean_function_from_sbox(sbox, bit)
        walsh = walsh_hadamard_transform(boolean_function)

        max_walsh = np.max(np.abs(walsh))
        nl = 128 - (max_walsh / 2)

        nl_values.append(nl)

    return min(nl_values), nl_values

# =========================
# BIC-NL dan BIC-SAC
# =========================

def calculate_nl_boolean(boolean_function):
    walsh = walsh_hadamard_transform(boolean_function)
    max_walsh = np.max(np.abs(walsh))
    nl = 128 - (max_walsh / 2)
    return nl


def calculate_sac_boolean(boolean_function):
    total_changes = 0
    total_tests = 0

    for x in range(256):
        for bit in range(8):
            flipped_x = x ^ (1 << bit)

            if boolean_function[x] != boolean_function[flipped_x]:
                total_changes += 1

            total_tests += 1

    return total_changes / total_tests


def calculate_bic_nl(sbox):
    bic_nl_values = []

    for i in range(8):
        for j in range(i + 1, 8):
            fi = boolean_function_from_sbox(sbox, i)
            fj = boolean_function_from_sbox(sbox, j)

            combined_function = fi ^ fj

            nl = calculate_nl_boolean(combined_function)
            bic_nl_values.append(nl)

    return min(bic_nl_values), bic_nl_values


def calculate_bic_sac(sbox):
    bic_sac_values = []

    for i in range(8):
        for j in range(i + 1, 8):
            fi = boolean_function_from_sbox(sbox, i)
            fj = boolean_function_from_sbox(sbox, j)

            combined_function = fi ^ fj

            sac = calculate_sac_boolean(combined_function)
            bic_sac_values.append(sac)

    return sum(bic_sac_values) / len(bic_sac_values), bic_sac_values


# =========================
# Evaluasi Utama
# =========================

def evaluate_sbox(sbox):
    nl_min, nl_values = calculate_nl(sbox)
    bic_nl_min, bic_nl_values = calculate_bic_nl(sbox)
    bic_sac_avg, bic_sac_values = calculate_bic_sac(sbox)

    return {
        "NL": nl_min,
        "NL Detail": nl_values,
        "SAC": calculate_sac(sbox),
        "DAP": calculate_dap(sbox),
        "LAP": calculate_lap(sbox),
        "BIC-NL": bic_nl_min,
        "BIC-NL Detail": bic_nl_values,
        "BIC-SAC": bic_sac_avg,
        "BIC-SAC Detail": bic_sac_values
    }