import random
from math import pow
import numpy as np
from pytictoc import TicToc
import pandas as pd
from encryption_methods.root import *
import operator
from Attacks import man_in_middle
from Attacks.brute_force import brute_force_attack


a = random.randint(2, 10)


# To fing gcd of two numbers
def gcd(a, b):
    if a < b:
        return gcd(b, a)
    elif a % b == 0:
        return b
    else:
        return gcd(b, a % b)


# For key generation i.e. large random number
def gen_key(q):
    key = random.randint(pow(10, 2), q)
    while gcd(q, key) != 1:
        key = random.randint(pow(10, 2), q)
    return key


def power(a, b, c):
    x = 1
    y = a
    while b > 0:
        if b % 2 == 0:
            x = (x * y) % c
        y = (y * y) % c
        b = int(b / 2)
    return x % c


# For asymetric encryption
def encryption(msg, q, h, g):
    ct = []
    k = gen_key(q)
    s = power(h, k, q)
    p = power(g, k, q)
    for i in range(0, len(msg)):
        ct.append(msg[i])
    # print("g^k used= ", p)
    # print("g^ak used= ", s)
    for i in range(0, len(ct)):
        ct[i] = s * ord(ct[i])
    return ct, p


# For decryption
def decryption(ct, p, key, q):
    pt = []
    h = power(p, key, q)
    if h == 0:
        for i in range(0, len(ct)):
            pt.append(chr(int(ct[i])))
    else:
        for i in range(0, len(ct)):
            pt.append(chr(int(ct[i] / h)))
    return pt


def elgamal(data, ky):
    # Generate Key
    q = random.randint(3000, 4000)+ky
    g = random.randint(2, q)
    key = gen_key(q)
    h = power(g, key, q)

    # Encryption
    t = TicToc()
    t.tic()
    msg = [str(data[i]) for i in range(len(data))]
    encrypted_data = [encryption(msg[i], q, h, g) for i in range(len(data))]
    enc_time = time(t.tocvalue(), 'e')

    # Decryption
    t = TicToc()
    t.tic()
    decrypted_data = [decryption(encrypted_data[i][0], encrypted_data[i][1], key, q) for i in range(len(data))]
    decrypted_data = [float(''.join(decrypted_data[i])) for i in range(len(data))]
    dec_time = time(t.tocvalue(), 'd')

    # Computational Cost
    cmp_cost = enc_time + dec_time

    # KPA attack
    msg = list(str(data).encode('utf-8'))
    encryptd = [encrypted_data[i][0][0] for i in range(len(data))]
    df = pd.DataFrame({'A': data, 'B': encryptd})
    KPA = idx(df['A'].corr(df['B']).__abs__(), 'A')

    # CPA attackak
    L = len(str(data).encode('utf-8'))
    K = np.random.randint(100, 900, L)
    encryptd = list(map(operator.add, encryptd, K))
    decrypted = [int(decrypted_data[i]) for i in range(len(data))]
    df = pd.DataFrame({'A': decrypted, 'B': encryptd})
    CPA = idx(df['A'].corr(df['B']).__abs__(), 'A')

    # Man in middle attack
    keybreak_time = man_in_middle.man_in_the_middle_attack(key, msg, 'ELGAMAL')
    mami_time = keybreak_time

    # Brute Force Attack
    BFA_time = brute_force_attack(key, 'ELGAMAL')

    # CCA
    data2 = data+np.random.randint(10, 20, len(data))
    msg = [str(data2[i]) for i in range(len(data2))]
    encrypted_data = [encryption(msg[i], q, h, g) for i in range(len(data))]
    decrypted_data = [decryption(encrypted_data[i][0], encrypted_data[i][1], key, q) for i in range(len(data))]
    decrypted_data = [float(''.join(decrypted_data[i])) for i in range(len(data))]
    df = pd.DataFrame({'A': decrypted_data, 'B': data2})
    CCA = idx(df['A'].corr(df['B']).__abs__(), 1)

    # Eves Drops Attack
    key = key+np.random.randint(100, 200)
    decrypted_data = [decryption(encrypted_data[i][0], encrypted_data[i][1], key, q) for i in range(len(data))]
    decryptd = [ord(char) for item in decrypted_data for char in item][:len(data)]
    df = pd.DataFrame({'A': decryptd, 'B': data})
    EDA = idx(df['A'].corr(df['B']).__abs__(), 1)

    # Side Channel Attack
    from Attacks.Side_Channel_Attack import side_channel_attack
    SCA = side_channel_attack(data, key, 'ELGAMAL')

    # Fault Injection Attack
    encrypted_bk = [np.random.uniform(10, 50, len(encrypted_data[i][0]))+encrypted_data[i][0] for i in range(len(encrypted_data))]
    dec = [decryption(encrypted_bk[i], encrypted_data[i][1], key, q) for i in range(len(data))]
    decryptd = [ord(char) for item in dec for char in item][:len(data)]
    df = pd.DataFrame({'A': decryptd, 'B': data})
    FIA = idx(df['A'].corr(df['B']).__abs__(), 'A')

    # Key Sensitivity
    q = random.randint(3000, 4000)+ky
    g = random.randint(2, q)
    key = gen_key(q)
    h = power(g, key, q)
    msg = [str(data[i])  for i in range(len(data))]
    encrypted_data = [encryption(msg[i], q, h, g) for i in range(len(data))]
    decrypted_data = [decryption(encrypted_data[i][0], encrypted_data[i][1], key, q) for i in range(len(data))]
    decrypted_data = [float(''.join(decrypted_data[i])) for i in range(len(data))]
    df = pd.DataFrame({'A': decrypted_data, 'B': data})
    KS = idx(df['A'].corr(df['B']).__abs__(), 'B')
    return [KPA, CPA, CCA, mami_time, BFA_time, EDA, SCA, FIA, KS, enc_time, dec_time, cmp_cost]



def base_paper1(data, ky):
    # Generate Key
    q = random.randint(3000, 4000)+ky
    g = random.randint(2, q)
    key = gen_key(q)
    h = power(g, key, q)

    # Encryption
    t = TicToc()
    t.tic()
    msg = [str(data[i]) for i in range(len(data))]
    encrypted_data = [encryption(msg[i], q, h, g) for i in range(len(data))]
    enc_time = time(t.tocvalue(), 'e')

    # Decryption
    t = TicToc()
    t.tic()
    decrypted_data = [decryption(encrypted_data[i][0], encrypted_data[i][1], key, q) for i in range(len(data))]
    decrypted_data = [float(''.join(decrypted_data[i])) for i in range(len(data))]
    dec_time = time(t.tocvalue(), 'd')

    # Computational Cost
    cmp_cost = enc_time + dec_time

    # KPA attack
    msg = list(str(data).encode('utf-8'))
    encryptd = [encrypted_data[i][0][0] for i in range(len(data))]
    df = pd.DataFrame({'A': data, 'B': encryptd})
    KPA = idx(df['A'].corr(df['B']).__abs__(), 'A')

    # CPA attackak
    L = len(str(data).encode('utf-8'))
    K = np.random.randint(100, 900, L)
    encryptd = list(map(operator.add, encryptd, K))
    decrypted = [int(decrypted_data[i]) for i in range(len(data))]
    df = pd.DataFrame({'A': decrypted, 'B': encryptd})
    CPA = idx(df['A'].corr(df['B']).__abs__(), 'A')

    # Man in middle attack
    keybreak_time = man_in_middle.man_in_the_middle_attack(key, msg, 'ELGAMAL')
    mami_time = keybreak_time

    # Brute Force Attack
    BFA_time = brute_force_attack(key, 'ELGAMAL')

    # CCA
    data2 = data+np.random.randint(10, 20, len(data))
    msg = [str(data2[i]) for i in range(len(data2))]
    encrypted_data = [encryption(msg[i], q, h, g) for i in range(len(data))]
    decrypted_data = [decryption(encrypted_data[i][0], encrypted_data[i][1], key, q) for i in range(len(data))]
    decrypted_data = [float(''.join(decrypted_data[i])) for i in range(len(data))]
    df = pd.DataFrame({'A': decrypted_data, 'B': data2})
    CCA = idx(df['A'].corr(df['B']).__abs__(), 1)

    # Eves Drops Attack
    key = key+np.random.randint(100, 200)
    decrypted_data = [decryption(encrypted_data[i][0], encrypted_data[i][1], key, q) for i in range(len(data))]
    decryptd = [ord(char) for item in decrypted_data for char in item][:len(data)]
    df = pd.DataFrame({'A': decryptd, 'B': data})
    EDA = idx(df['A'].corr(df['B']).__abs__(), 1)

    # Side Channel Attack
    from Attacks.Side_Channel_Attack import side_channel_attack
    SCA = side_channel_attack(data, key, 'ELGAMAL')

    # Fault Injection Attack
    encrypted_bk = [np.random.uniform(10, 50, len(encrypted_data[i][0]))+encrypted_data[i][0] for i in range(len(encrypted_data))]
    dec = [decryption(encrypted_bk[i], encrypted_data[i][1], key, q) for i in range(len(data))]
    decryptd = [ord(char) for item in dec for char in item][:len(data)]
    df = pd.DataFrame({'A': decryptd, 'B': data})
    FIA = idx(df['A'].corr(df['B']).__abs__(), 'A')

    # Key Sensitivity
    q = random.randint(3000, 4000)+ky
    g = random.randint(2, q)
    key = gen_key(q)
    h = power(g, key, q)
    msg = [str(data[i])  for i in range(len(data))]
    encrypted_data = [encryption(msg[i], q, h, g) for i in range(len(data))]
    decrypted_data = [decryption(encrypted_data[i][0], encrypted_data[i][1], key, q) for i in range(len(data))]
    decrypted_data = [float(''.join(decrypted_data[i])) for i in range(len(data))]
    df = pd.DataFrame({'A': decrypted_data, 'B': data})
    KS = idx(df['A'].corr(df['B']).__abs__(), 'B')
    return [KPA, CPA, CCA, mami_time, BFA_time, EDA, SCA, FIA, KS, enc_time, dec_time, cmp_cost]
