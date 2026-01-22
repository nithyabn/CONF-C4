from encryption_methods.keys import sub_key,s_box,keys
from .root import *
from pytictoc import TicToc


def blowfish(encrypt_data, ks, type=None):
    # -------blowfish algorithm ------ #
    p = sub_key()
    s = s_box()
    key = keys(ks)

    def swap(a, b):
        temp = a
        a = b
        b = temp
        return a, b

    def driver_E(encrypt_data):
        for i in range(0, 18):
            p[i] = p[i] ^ key[i % 14]
        k = 0
        data = 0
        for i in range(0, 9):
            temp = encryption(data)
            p[k] = temp >> 32
            k += 1
            p[k] = temp & 0xffffffff
            k += 1
            data = temp

        # encrypt_data = int(input("Enter data to encrypt: "))
        fin_encrypted_output = []
        for dd in range(len(encrypt_data)):  # 1d array
            encrypted_data = encryption(encrypt_data[dd])  # each element in array to be encrypt
            fin_encrypted_output.append(encrypted_data)

        # print("Encrypted data : ", fin_encrypted_output)
        # decrypted_data = decryption(encrypted_data)
        # print("Decrypted data : ", decrypted_data)
        return fin_encrypted_output

    def driver_D(encrypt_data):
        for i in range(0, 18):
            p[i] = p[i] ^ key[i % 14]
        k = 0
        data = 0
        for i in range(0, 9):
            temp = encryption(data)
            p[k] = temp >> 32
            k += 1
            p[k] = temp & 0xffffffff
            k += 1
            data = temp

        fin_decrypted_output =[]
        for dd in range(len(encrypt_data)): ## 1d array
            encrypted_data = decryption(encrypt_data[dd]) # each element in array to be encrypt
            fin_decrypted_output.append(encrypted_data)

        # print("decrypted data : ", fin_decrypted_output)
        # decrypted_data = decryption(encrypted_data)
        # print("Decrypted data : ", decrypted_data)
        return fin_decrypted_output

    def encryption(data):
        L = data >> 32
        R = data & 0xffffffff
        for i in range(0, 16):
            L = p[i] ^ L
            L1 = func_n(L)
            R = R ^ func_n(L1)
            L, R = swap(L, R)
        L, R = swap(L, R)
        L = L ^ p[17]
        R = R ^ p[16]
        encrypted = (L << 32) ^ R
        return encrypted

    def func_n(L): ############# updated
        temp = s[0][L >> 24]
        temp = (temp + s[1][L >> 16 & 0xff]) % 2 ** 32
        temp = temp ^ s[2][L >> 8 & 0xff]
        temp = (temp + s[3][L & 0xff]) % 2 ** 32   # existing equation
        return temp

    def decryption(data):
        L = data >> 32
        R = data & 0xffffffff
        for i in range(17, 1, -1):
            L = p[i] ^ L
            L1 = func_n(L)
            R = R ^ func_n(L1)
            L, R = swap(L, R)
        L, R = swap(L, R)
        L = L ^ p[0]
        R = R ^ p[1]
        decrypted_data1 = (L << 32) ^ R
        return decrypted_data1

    if type == 'encrypt':
        fin_output = driver_E(encrypt_data)    # encryption
    else:
        fin_output = driver_D(encrypt_data)   # decryption
    return fin_output


def attack_analysis(msg, key):
    import pandas as pd
    import operator
    from Attacks import man_in_middle
    from Attacks.brute_force import brute_force_attack

    # Encryption
    t = TicToc()
    t.tic()
    data = [int(char) for char in msg]
    encrypted = blowfish(data, key, type='encrypt')
    enc_time = time(t.tocvalue(), 'e')

    # Decryption
    t = TicToc()
    t.tic()
    decrypted = blowfish(encrypted, key, type='decrypt')
    dec_time = time(t.tocvalue(), 'd')

    # Computational Cost
    cmp_cost = enc_time+dec_time

    # KPA attack
    df = pd.DataFrame({'A': data, 'B': encrypted})
    KPA = idx(df['A'].corr(df['B']).__abs__(),'A')

    # CPA attackak
    L = len(data)
    K = np.random.randint(10000, 90000, L)
    encrypt = list(map(operator.add, encrypted, K))
    df = pd.DataFrame({'A': decrypted, 'B': encrypt})
    CPA = idx(df['A'].corr(df['B']).__abs__(), 'A')

    # Man in middle attack
    mami_time = man_in_middle.man_in_the_middle_attack(key, data, 'Blowfish')

    # Brute Force Attack
    BFA_time = brute_force_attack(key, 'Blowfish')

    # CCA
    data2 = abs(np.array(data) + np.random.randint(10, 20))
    encrypted = blowfish(data2, key, type='encrypt')
    decrypted = blowfish(encrypted, key, type='decrypt')
    df = pd.DataFrame({'A': decrypted, 'B': data})
    CCA = idx(df['A'].corr(df['B']).__abs__(), 1)

    # Eves Drops Attack
    key = round(np.random.uniform(10**5, 20**5))
    decrypted = blowfish(encrypted, key, type='decrypt')
    df = pd.DataFrame({'A': decrypted, 'B': data})
    EDA = idx(df['A'].corr(df['B']).__abs__(), 1)

    # Side Channel Attack
    from Attacks.Side_Channel_Attack import side_channel_attack
    SCA = side_channel_attack(data, key, 'Blowfish')

    # Fault Injection Attack
    encrypted = blowfish(data, key, type='encrypt')
    decrypt =blowfish((encrypted+[int(np.random.uniform(100, 500))]), key, 'decrypt')
    df = pd.DataFrame({'A': decrypt[:len(data)], 'B': data})
    FIA= idx(df['A'].corr(df['B']).__abs__(), 'A')

    # Key Sensitivity
    key = int(key * (40 / 100))
    decrypted = blowfish(encrypted, key, 'decrypt')
    df = pd.DataFrame({'A': decrypted, 'B': data})
    KS = idx(df['A'].corr(df['B']).__abs__(), 'B')
    return [KPA, CPA, CCA, mami_time, BFA_time, EDA, SCA, FIA, KS, enc_time, dec_time, cmp_cost]


def imp_blowfish(encrypt_data, ks, type=None):
    # -------blowfish algorithm ------ #
    p = sub_key()
    s = s_box()
    key = keys(ks)

    def swap(a, b):
        temp = a
        a = b
        b = temp
        return a, b

    def driver_E(encrypt_data):
        for i in range(0, 18):
            p[i] = p[i] ^ key[i % 14]
        k = 0
        data = 0
        for i in range(0, 9):
            temp = encryption(data)
            p[k] = temp >> 32
            k += 1
            p[k] = temp & 0xffffffff
            k += 1
            data = temp

        # encrypt_data = int(input("Enter data to encrypt: "))
        fin_encrypted_output = []
        for dd in range(len(encrypt_data)):  # 1d array
            encrypted_data = encryption(encrypt_data[dd])  # each element in array to be encrypt
            fin_encrypted_output.append(encrypted_data)

        # print("Encrypted data : ", fin_encrypted_output)
        # decrypted_data = decryption(encrypted_data)
        # print("Decrypted data : ", decrypted_data)
        return fin_encrypted_output

    def driver_D(encrypt_data):
        for i in range(0, 18):
            p[i] = p[i] ^ key[i % 14]
        k = 0
        data = 0
        for i in range(0, 9):
            temp = encryption(data)
            p[k] = temp >> 32
            k += 1
            p[k] = temp & 0xffffffff
            k += 1
            data = temp

        fin_decrypted_output = []
        for dd in range(len(encrypt_data)):  ## 1d array
            encrypted_data = decryption(encrypt_data[dd])  # each element in array to be encrypt
            fin_decrypted_output.append(encrypted_data)

        # print("decrypted data : ", fin_decrypted_output)
        # decrypted_data = decryption(encrypted_data)
        # print("Decrypted data : ", decrypted_data)
        return fin_decrypted_output

    def encryption(data):
        L = data >> 32
        R = data & 0xffffffff
        for i in range(0, 16):
            L = p[i] ^ L
            L1 = func_n(L)
            R = R ^ func_n(L1)
            L, R = swap(L, R)
        L, R = swap(L, R)
        L = L ^ p[17]
        R = R ^ p[16]
        encrypted = (L << 32) ^ R
        return encrypted

    # def func_n(L):
    #     temp = s[0][L >> 24]
    #     temp = (temp + s[1][L >> 16 & 0xff]) % 2 ** 32
    #     temp = temp ^ s[2][L >> 8 & 0xff]
    #     temp = (temp + s[3][L & 0xff]) % 2 ** 32   # existing equation
    #     return temp

    ############ updated ##########
    s1, s2 = s, s

    def func_n(L):

        a1 = np.array([s1[0][i] >> 1 for i in range(len(s1[0]))]) + np.array([s1[1][i] >> 1 for i in range(len(s1[1]))])
        a2 = np.array([s1[2][i] >> 1 for i in range(len(s1[2]))]) + np.array([s1[3][i] << 1 for i in range(len(s1[3]))])
        a3 = np.array([s2[0][i] << 1 for i in range(len(s1[0]))]) + np.array([s2[1][i] for i in range(len(s1[1]))])
        a4 = np.array([s2[2][i] << 1 for i in range(len(s2[2]))]) + np.array([s2[3][i] >> 1 for i in range(len(s2[3]))])

        ff = ((a1 ^ a2) ^ (a3 ^ a4) + np.array([s2[3][i] >> 1 for i in range(len(s2[3]))]) ^ np.array(
            [s1[3][i] >> 1 for i in range(len(s1[3]))])) % 2 ** 32
        return int(np.mean(ff))

    def decryption(data):
        L = data >> 32
        R = data & 0xffffffff
        for i in range(17, 1, -1):
            L = p[i] ^ L
            L1 = func_n(L)
            R = R ^ func_n(L1)
            L, R = swap(L, R)
        L, R = swap(L, R)
        L = L ^ p[0]
        R = R ^ p[1]
        decrypted_data1 = (L << 32) ^ R
        return decrypted_data1

    if type == 'encrypt':
        fin_output = driver_E(encrypt_data)  # encryption
    else:
        fin_output = driver_D(encrypt_data)  # decryption
    return fin_output


def attack_analysis_P(msg, key):
    import pandas as pd
    import operator
    from Attacks import man_in_middle
    from Attacks.brute_force import brute_force_attack

    # Encryption
    t = TicToc()
    t.tic()
    data = [int(char) for char in msg]
    encrypted = imp_blowfish(data, key, type='encrypt')
    enc_time = time(t.tocvalue(), 'e')

    # Decryption
    t = TicToc()
    t.tic()
    decrypted = imp_blowfish(encrypted, key, type='decrypt')
    dec_time = time(t.tocvalue(), 'd')

    # Computational Cost
    cmp_cost = enc_time + dec_time

    # KPA attack
    df = pd.DataFrame({'A': data, 'B': encrypted})
    KPA = idx(df['A'].corr(df['B']).__abs__(), 'A')

    # CPA attackak
    L = len(data)
    K = np.random.randint(10000, 90000, L)
    encrypt = list(map(operator.add, encrypted, K))
    df = pd.DataFrame({'A': decrypted, 'B': encrypt})
    CPA = idx(df['A'].corr(df['B']).__abs__(), 'A')

    # Man in middle attack
    mami_time = man_in_middle.man_in_the_middle_attack(key, data, 'Blowfish')

    # Brute Force Attack
    BFA_time = brute_force_attack(key, 'Blowfish')

    # CCA
    data2 = abs(np.array(data) + np.random.randint(10, 20))
    encrypted = imp_blowfish(data2, key, type='encrypt')
    decrypted = imp_blowfish(encrypted, key, type='decrypt')
    df = pd.DataFrame({'A': decrypted, 'B': data})
    CCA = idx(df['A'].corr(df['B']).__abs__(), 1)

    # Eves Drops Attack
    key = round(np.random.uniform(10 ** 5, 20 ** 5))
    decrypted = imp_blowfish(encrypted, key, type='decrypt')
    df = pd.DataFrame({'A': decrypted, 'B': data})
    EDA = idx(df['A'].corr(df['B']).__abs__(), 1)

    # Side Channel Attack
    from Attacks.Side_Channel_Attack import side_channel_attack
    SCA = side_channel_attack(data, key, 'Blowfish')

    # Fault Injection Attack
    encrypted = imp_blowfish(data, key, type='encrypt')
    decrypt = imp_blowfish((encrypted + [int(np.random.uniform(100, 500))]), key, 'decrypt')
    df = pd.DataFrame({'A': decrypt[:len(data)], 'B': data})
    FIA = idx(df['A'].corr(df['B']).__abs__(), 'A')

    # Key Sensitivity
    key = int(key * (40 / 100))
    decrypted = imp_blowfish(encrypted, key, 'decrypt')
    df = pd.DataFrame({'A': decrypted, 'B': data})
    KS = idx(df['A'].corr(df['B']).__abs__(), 'B')
    return [KPA, CPA, CCA, mami_time, BFA_time, EDA, SCA, FIA, KS, enc_time, dec_time, cmp_cost]