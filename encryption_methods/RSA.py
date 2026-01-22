import random

import numpy as np
import pandas as pd
import operator
from Attacks import man_in_middle
from Attacks.brute_force import brute_force_attack
from pytictoc import TicToc
from encryption_methods.root import *
def egcd(a, b):
    if a == 0:
        return (b, 0, 1)
    else:
        g, y, x = egcd(b % a, a)
        return (g, x - (b // a) * y, y)


'''
calculates the gcd of two ints
'''


def gcd(a, b):
    while b != 0:
        a, b = b, a % b
    return a


'''
checks if a number is a prime
'''


def is_prime(num):
    if num == 2:
        return True
    if num < 2 or num % 2 == 0:
        return False
    for n in range(3, int(num ** 0.5) + 2, 2):
        if num % n == 0:
            return False
    return True


def generateRandomPrim():
    while (1):
        max_PrimLength=1000
        ranPrime = random.randint(0, max_PrimLength)
        if is_prime(ranPrime):
            return ranPrime


def generate_keyPairs():
    p = generateRandomPrim()
    q = generateRandomPrim()

    n = p * q
    # print("n ", n)
    '''phi(n) = phi(p)*phi(q)'''
    phi = (p - 1) * (q - 1)
    # print("phi ", phi)

    '''choose e coprime to n and 1 > e > phi'''
    e = random.randint(1, phi)
    g = gcd(e, phi)
    while g != 1:
        e = random.randint(1, phi)
        g = gcd(e, phi)

    # print("e=", e, " ", "phi=", phi)
    '''d[1] = modular inverse of e and phi'''
    d = egcd(e, phi)[1]

    '''make sure d is positive'''
    d = d % phi
    if (d < 0):
        d += phi

    return ((e, n), (d, n))


def decrypt(ctext, private_key):
    try:
        key, n = private_key
        text = [chr(pow(char, key, n)) for char in ctext]
        return text
    except TypeError as e:
        print(e)


def encrypt(text, public_key):
    key, n = public_key
    ctext = [pow(ord(char), key, n) for char in text]
    return ctext


def rsa(data, key):
    # Encryption
    public_key, private_key = generate_keyPairs()
    # print("Public: ", public_key)
    # print("Private: ", private_key)
    t = TicToc()
    t.tic()
    msg = [str(i) for i in data]
    encrypted_data = [encrypt(str(i), public_key)  for i in data]
    enc_time = time(t.tocvalue(),'e')

    # Decryption
    t = TicToc()
    t.tic()
    decrypted = [decrypt(encrypted_data[i], private_key) for i in range(len(data))]
    decrypted_data = [float(''.join(decrypted[i])) for i in range(len(data))]
    dec_time = time(t.tocvalue(), 'd')

    # Computational Cost
    cmp_cost = enc_time+dec_time

    # KPA attack
    df = pd.DataFrame({'A': data, 'B': [encrypted_data[i][0] for i in range(len(data))]})
    KPA=idx(df['A'].corr(df['B']).__abs__(), 'A')

    # CPA attackak
    K = np.random.randint(100, 900, len(data))
    encryptd = list(map(operator.add, encrypted_data, K))
    df = pd.DataFrame({'A': decrypted_data, 'B': [encryptd[i][0] for i in range(len(data))]})
    CPA = idx(df['A'].corr(df['B']).__abs__(),'A')

    # Man in middle attack
    keybreak_time = man_in_middle.man_in_the_middle_attack(public_key, data, 'RSA')
    mami_time = keybreak_time

    # Brute Force Attack
    BFA_time = brute_force_attack(public_key, 'RSA')

    # CCA
    data2 = data+np.random.randint(10, 20, len(data))
    msg = [str(i) for i in data2]
    encrypt_data = [encrypt(str(i), public_key)  for i in data2]
    decrypted = [decrypt(encrypt_data[i], private_key) for i in range(len(data))]
    decrypted_data = [float(''.join(decrypted[i])) for i in range(len(data))]
    df = pd.DataFrame({'A': decrypted_data, 'B': data})
    CCA = idx(df['A'].corr(df['B']).__abs__(), 1)

    # Eves Drops Attack
    keys = private_key.__add__(tuple([22556]))[1:]
    decryptd_ = [decrypt(encrypt_data[i], keys) for i in range(len(data))]
    decryptd = [ord(char) for item in decryptd_ for char in item][:len(data)]
    df = pd.DataFrame({'A': decryptd, 'B': data})
    EDA = idx(df['A'].corr(df['B']).__abs__(), 1)

    # Side Channel Attack
    from Attacks.Side_Channel_Attack import side_channel_attack
    SCA = side_channel_attack(data, key, 'RSA')

    # Fault Injection Attack
    encrypted_bk = [int(np.random.uniform(10, 50)) + i[0] for i in encrypt_data]
    decryptd = [ord(char) for char in decrypt(encrypted_bk, private_key)]
    df = pd.DataFrame({'A': decryptd, 'B': data})
    FIA = idx(df['A'].corr(df['B']).__abs__(), 'A')

    # Key Sensitivity
    private_key1 = int(private_key[0] + (key * (40 / 100)))
    private_key2 = int(private_key[1] + (key * (40 / 100)))
    keys = tuple((private_key1, private_key2))
    decrypted_data = [decrypt(encrypt_data[i], keys) for i in range(len(data))]
    decryptd = [ord(char) for item in decrypted_data for char in item][:len(data)]
    df = pd.DataFrame({'A': decryptd, 'B':data})
    KS = idx(df['A'].corr(df['B']).__abs__(), 'B')
    return [KPA, CPA, CCA, mami_time, BFA_time, EDA, SCA, FIA, KS, enc_time, dec_time, cmp_cost]