from cryptography.fernet import Fernet
from pytictoc import TicToc
import pandas as pd
import operator
from Attacks import man_in_middle
from Attacks.brute_force import brute_force_attack
from encryption_methods.root import *


def power_consumption(key):
    # Hypothetical power consumption function
    if int.from_bytes(key, "little") == np.sum(int.from_bytes(key, "little")):
     return key  # Example: Sum of key bytes


def fernet(data, ky):
    # key is generated
    key = Fernet.generate_key()+bytes(ky)
    ciper = Fernet(key)

    # Encryption
    a = data
    msg = [str(a[i]).encode('utf-8') for i in range(len(data))]
    t = TicToc()
    t.tic()
    encrypted_data=[ciper.encrypt(msg[i]) for i in range(len(data))]
    enc_time = time(t.tocvalue(), 'e')

    # Decryption
    t = TicToc()
    t.tic()
    L = len(str(data).encode('utf-8'))
    decrypted = [(ciper.decrypt(encrypted_data[i])).decode() for i in range(len(data))]
    a = [decrypted[i].split('\x00')[0] for i in range(len(data))]
    decrypted_data=np.array([float(i) for i in a])
    dec_time = time(t.tocvalue(), 'd')

    # Computational Cost
    cmp_cost = enc_time+dec_time

    # KPA attack
    encrypt = [sum(list(encrypted_data[i])) for i in range(len(data))]
    df = pd.DataFrame({'A': data, 'B': encrypt})
    KPA = df['A'].corr(df['B']).__abs__()

    # CPA attackak
    L = len(str(data).encode('utf-8'))
    K = np.random.randint(100, 900, L)
    decrypt = list(str(decrypted_data).encode('utf-8'))[:L]
    encrypt = list(map(operator.add, decrypt, K))
    df = pd.DataFrame({'A': decrypt, 'B': encrypt})
    CPA=idx(df['A'].corr(df['B']).__abs__(), 'A')

    # Man in middle attack
    msg = list(str(data).encode('utf-8'))
    keybreak_time = man_in_middle.man_in_the_middle_attack(key, msg, 'FERNET')
    mami_time = keybreak_time

    # Brute Force Attack
    BFA_time = brute_force_attack(key, 'FERNET')

    # CCA
    data2 = data + np.random.randint(10, 20, len(data))
    msg = [str(data2[i]).encode('utf-8') for i in range(len(data))]
    encrypted_data = [ciper.encrypt(msg[i]) for i in range(len(data))]
    decrypted = [(ciper.decrypt(encrypted_data[i])).decode() for i in range(len(data))]
    decrypted_data = [float(decrypted[i]) for i in range(len(data))]
    msg = list(str(data2).encode('utf-8'))
    df = pd.DataFrame({'A': decrypted_data, 'B': data})
    CCA = idx(df['A'].corr(df['B']).__abs__(), 1)

    # Eves Drops Attack
    decrypted = [sum(list(ciper.decrypt(encrypted_data[i]))) for i in range(len(data))]
    df = pd.DataFrame({'A': decrypted, 'B': data})
    EDA = idx(df['A'].corr(df['B']).__abs__(), 1)

    # Side Channel Attack
    from Attacks.Side_Channel_Attack import side_channel_attack
    SCA = side_channel_attack(data, key, 'FERNET')

    # Fault Injection Attack
    encrypted_bk = [encrypted_data[i]+bytes(np.random.randint(10, 20)) for i in range(len(data))]
    decryptd = [sum(list(ciper.decrypt(encrypted_bk[i]))) for i in range(len(data))]
    df = pd.DataFrame({'A': decryptd, 'B': data})
    FIA = idx(df['A'].corr(df['B']).__abs__(), 'A')

    # Key Sensitivity
    keys = Fernet.generate_key()+bytes(int(ky*40/100))
    ciper = Fernet(keys)
    msg = str(data).encode('utf-8')
    encrypted_data = ciper.encrypt(msg)
    msg = list(str(data).encode('utf-8'))
    decrypted = list(ciper.decrypt(encrypted_data))
    df = pd.DataFrame({'A': decrypted, 'B':msg})
    KS = idx(df['A'].corr(df['B']).__abs__(), 'B')
    return [KPA, CPA, CCA, mami_time, BFA_time, EDA, SCA, FIA, KS, enc_time, dec_time, cmp_cost]

