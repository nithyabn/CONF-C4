from pytictoc import TicToc
import pandas as pd
import numpy as np
import operator
from  Attacks import man_in_middle
from Attacks.brute_force import brute_force_attack
from encryption_methods.root import *


class ecc():
    def __init__(self):
        self.k = 10

    def encrypt(self, data, public_key, secret_key, curve_point):
        CP1 = (self.k * curve_point) + secret_key
        CP2 = data + (self.k * public_key) + secret_key
        return CP1, CP2

    def decrypt(self, secret_key, private_key, CP1, CP2):
        M = (CP2 - (private_key * (CP1 - secret_key))) - secret_key
        return M


class improved_ecc():
    def __init__(self):
        self.k = 10

    def encrypt(self, data, public_key, secret_key, curve_point, private_key):
        CP1 = ((self.k*curve_point) + secret_key) + ((self.k * public_key) + private_key) + \
              (public_key + (private_key * secret_key) + curve_point)
        CP2 = data+(curve_point * (public_key + private_key + curve_point) *secret_key) +CP1
        return CP1, CP2

    def decrypt(self, secret_key, private_key, CP1, CP2, curve_point, public_key):
        M = CP2 - ((curve_point * (public_key + private_key + curve_point) *secret_key) + CP1)
        return M


def ecc_encryption(data, key, condition):
    # Elliptic Curve Cryptography
    # Private key
    betak = key
    # Point on the curve
    Pc = 36
    # Public key
    alphak = betak * Pc
    # Secret Key
    gammak = alphak + betak + Pc
    if condition == "improved ECC":
        cipher_txt = improved_ecc()
        CP1, CP2 = cipher_txt.encrypt(data, alphak, gammak, Pc, betak)
    else :
        cipher_txt = ecc()
        CP1, CP2 = cipher_txt.encrypt(data, alphak, gammak, Pc)
    return CP1, CP2


def ecc_decryption(CP1, CP2, key, condition):
    # Private key
    betak = key
    # Point on the curve
    Pc = 36
    # Public key
    alphak = betak * Pc
    # Secret Key
    gammak = alphak + betak + Pc
    if condition == "improved ECC":
        cipher_txt = improved_ecc()
        Pcalphak = betak * Pc
        decrypt_msg = cipher_txt.decrypt(gammak, betak, CP1, CP2, Pc, alphak)
    else:
        cipher_txt = ecc()
        decrypt_msg = cipher_txt.decrypt(gammak, betak, CP1, CP2)
    return decrypt_msg


def attack_anal(data, key, condition):
    betak = key
    # Encryption
    t = TicToc()
    t.tic()
    encrypted = [ecc_encryption(data[i], betak, condition) for i in range(len(data))]
    enc_time = time(t.tocvalue(), 'e')

    # Decryption
    t = TicToc()
    t.tic()
    decrypted = [ecc_decryption(encrypted[i][0], encrypted[i][1], betak, condition) for i in range(len(data))]
    dec_time = time(t.tocvalue(), 'd')

    # Computational Cost
    cmp_cost = enc_time+dec_time

    # KPA attack
    encrypt = [encrypted[i][1] for i in range(len(data))]
    df = pd.DataFrame({'A': data, 'B': encrypt})
    KPA = idx(df['A'].corr(df['B']).__abs__(), 'A')

    # CPA attackak
    L = len(data)
    K = np.random.randint(10000, 90000, L)
    encrypt = encrypt+K
    df = pd.DataFrame({'A': decrypted, 'B': encrypt})
    CPA = idx(df['A'].corr(df['B']).__abs__(), 'A')

    # Man in middle attack
    keybreak_time = man_in_middle.man_in_the_middle_attack(key, data, condition)
    mami_time = keybreak_time

    # Brute Force Attack
    BFA_time = brute_force_attack(key, condition)

    # CCA
    data2 = data + np.random.randint(10, 20, len(data))
    encrypted_data = [ecc_encryption(data2[i], betak, condition) for i in range(len(data2))]
    decrypted_data = [ecc_decryption(encrypted_data[i][0], encrypted_data[i][1], betak, condition) for i in range(len(data))]
    df = pd.DataFrame({'A': decrypted_data, 'B': data})
    CCA = idx(df['A'].corr(df['B']).__abs__(), 1)

    # Eves Drops Attack
    decrypted = [ecc_decryption(encrypted_data[i][0], encrypted_data[i][1], betak, condition) for i in
                      range(len(data))]
    df = pd.DataFrame({'A': decrypted, 'B': data})
    EDA = idx(df['A'].corr(df['B']).__abs__(), 1)

    # Side Channel Attack
    from Attacks.Side_Channel_Attack import side_channel_attack
    SCA = side_channel_attack(data, key, condition)

    # Fault Injection Attack
    msg = data
    encrypted1 = encrypt[:][0]+np.random.randint(10, 20, len(data))
    encrypted2 = encrypt[:][1] + np.random.randint(10, 20, len(data))
    decrypted = [ecc_decryption(encrypted1[i], encrypted2[i], betak, 'improved ECC') for i in range(len(data))]
    df = pd.DataFrame({'A': decrypted, 'B': msg})
    FIA = idx(df['A'].corr(df['B']).__abs__(), 'A')

    # Key Sensitivity
    keys = np.random.randint(1000, 9000) * int(key*40/100)
    encrypted_data = [ecc_encryption(data[i], keys, condition) for i in range(len(data))]
    decrypted_data = [ecc_decryption(encrypted_data[i][0], encrypted_data[i][0], keys, condition) for i in range(len(data))]
    df = pd.DataFrame({'A': decrypted_data, 'B':data})
    KS = idx(df['A'].corr(df['B']).__abs__(), 'B')
    return [KPA, CPA, CCA, mami_time, BFA_time, EDA, SCA, FIA, KS, enc_time, dec_time, cmp_cost]




