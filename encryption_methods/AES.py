from Cryptodome.Cipher import AES
from Cryptodome.Random import get_random_bytes
from encryption_methods.AES1 import get_sbox, AES
import pandas as pd
import operator
from Attacks import man_in_middle
from Attacks.brute_force import brute_force_attack
from pytictoc import TicToc
from encryption_methods.root import *


def aes(data, key):
    # Generate round key
    round_key = get_random_bytes(key)
    sbox, rsbox = get_sbox()
    ciper = AES(aes_sbox=sbox, reverse_aes_sbox=rsbox)

    # Encryption
    a = data
    msg = [str(a[i]).encode('utf-8') for i in range(len(data))]
    t = TicToc()
    t.tic()
    encrypted_data=[ciper.enc(round_key, msg[i]) for i in range(len(data))]
    enc_time = time(t.tocvalue(), 'e')

    # Decryption
    t = TicToc()
    t.tic()
    L = len(str(data).encode('utf-8'))
    decrypted = [(ciper.dec(round_key, encrypted_data[i])).decode() for i in range(len(data))]
    a = [decrypted[i].split('\x00')[0] for i in range(len(data))]
    decrypted_data=np.array([float(i) for i in a])
    dec_time = time(t.tocvalue(), 'd')

    # Computational Cost
    cmp_cost = enc_time+dec_time

    # KPA attack
    encrypt = [list(encrypted_data[i])[0] for i in range(len(data))]
    df = pd.DataFrame({'A':data , 'B': encrypt})
    KPA = df['A'].corr(df['B']).__abs__()

    # CPA attackak
    L = len(str(data).encode('utf-8'))
    K = np.random.randint(100, 900, L)
    encrypt_ = [list(map(operator.add, encrypted_data[i], K))[0] for i in range(len(data))]
    df = pd.DataFrame({'A': decrypted_data, 'B': encrypt_})
    CPA =idx(df['A'].corr(df['B']).__abs__(),'A')

    # Man in middle attack
    msg = list(str(data).encode('utf-8'))
    keybreak_time = man_in_middle.man_in_the_middle_attack(round_key, msg, 'AES')
    mami_time = keybreak_time

    # Brute Force Attack
    BFA_time = brute_force_attack(round_key, 'AES')

    # CCA
    data2 = data + np.random.randint(10, 20, len(data))
    msg = [str(data2[i]).encode('utf-8') for i in range(len(data))]
    round_key = get_random_bytes(key)
    sbox, rsbox = get_sbox()
    ciper = AES(aes_sbox=sbox, reverse_aes_sbox=rsbox)
    encrypted_data = [ciper.enc(round_key, msg[i]) for i in range(len(data))]
    decrypted = [(ciper.dec(round_key, encrypted_data[i])).decode() for i in range(len(data))]
    a = [decrypted[i].split('\x00')[0] for i in range(len(data))]
    decrypted_data = np.array([float(i) for i in a])
    df = pd.DataFrame({'A': decrypted_data, 'B': data})
    CCA = idx(df['A'].corr(df['B']).__abs__(), 1)

    # Eves Drops Attack
    round_key = get_random_bytes(key)
    msg = [str(a[i]).encode('utf-8') for i in range(len(data))]
    encrypted_data = [ciper.enc(round_key, msg[i]) for i in range(len(data))]
    decrypted = [(ciper.dec(round_key, encrypted_data[i])).decode() for i in range(len(data))]
    a = [decrypted[i].split('\x00')[0] for i in range(len(data))]
    decrypt = np.array([float(i) for i in a])
    EDA = idx(df['A'].corr(df['B']).__abs__(), 1)

    # Side Channel Attack
    from Attacks.Side_Channel_Attack import side_channel_attack
    SCA = side_channel_attack(data, key, 'AES')

    # Fault Injection Attack
    msg = [str(a[i]).encode('utf-8') for i in range(len(data))]
    decrypt = [list(ciper.dec(round_key, bytes(int(np.random.uniform(10, 50))) + encrypted_data[i]))[0] for i in range(len(data))]
    df = pd.DataFrame({'A': decrypt, 'B': data})
    FIA = idx(df['A'].corr(df['B']).__abs__(), 'A')

    # Key Sensitivity
    round_key = get_random_bytes(key)
    decrypt_ = [list(ciper.dec(round_key, encrypted_data[i]))[0] for i in range(len(data))]
    df = pd.DataFrame({'A': decrypt_, 'B':data})
    KS = idx(df['A'].corr(df['B']).__abs__(), 'B')
    return [KPA, CPA, CCA, mami_time, BFA_time, EDA, SCA, FIA, KS, enc_time, dec_time, cmp_cost]


