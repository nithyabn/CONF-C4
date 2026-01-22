import pandas as pd
import numpy as np
from encryption_methods.AES import get_sbox, AES
from Cryptodome.Random import get_random_bytes
from encryption_methods.Improved_Blowfish import imp_blowfish
from encryption_methods.Blowfish import blowfish
from encryption_methods.root import *
# from sm4 import SM4Key


def side_channel_attack(data, key, name):
    if name == 'AES':
        # Leakage model: Assume power consumption is proportional to the Hamming weight of the key
        def power_consumption(key):
            # Hypothetical power consumption function
            return np.count_nonzero(key)

        def perform_side_channel_attack(ciphertext, num_traces):
            sbox, rsbox = get_sbox()
            ciper = AES(aes_sbox=sbox, reverse_aes_sbox=rsbox)
            # Known ciphertext and number of power traces
            # Generate random key for AES encryption
            key = np.random.randint(0, 256, size=16, dtype=np.uint8)
            # Power consumption traces
            power_traces = []
            # Encrypt the known ciphertext using different keys and record power consumption
            for _ in range(num_traces):
                # Generate random key for each encryption
                random_key = np.random.randint(0, 256, size=16, dtype=np.uint8)
                # Encrypt the ciphertext using the random key
                ciphertext_enc = ciper.enc(round_key, msg)
                # Measure power consumption (leakage)
                power = power_consumption(random_key)
                power_traces.append(power)
            # Perform statistical analysis to deduce the secret key
            inferred_key = np.argmax(power_traces)
            return inferred_key

        round_key = get_random_bytes(16)
        sbox, rsbox = get_sbox()
        ciper = AES(aes_sbox=sbox, reverse_aes_sbox=rsbox)
        msg = str(np.array(data)).encode('utf-8')
        ciphertext = ciper.enc(round_key, msg)
        inferred_key = perform_side_channel_attack(ciphertext, num_traces=10)
        key = b'ThisIsA16ByteKey' + bytes(inferred_key)
        encrypted_data=ciper.enc(key, msg)

        msg = list(str(np.array(data)).encode('utf-8'))
        encrypt = list(encrypted_data)[:len(msg)]
        df = pd.DataFrame({'A': msg, 'B': encrypt})
        SCA = idx(df['A'].corr(df['B']).__abs__(),1)
        return SCA

    elif name == 'RSA':
        from encryption_methods.RSA import generate_keyPairs, encrypt
        # Leakage model: Assume power consumption is proportional to the Hamming weight of the key
        def power_consumption(key):
            # Hypothetical power consumption function
            return np.count_nonzero(key)

        def perform_side_channel_attack(ciphertext, num_traces):
            # Known ciphertext and number of power traces
            # Generate random key for AES encryption
            key = np.random.randint(0, 256, size=16, dtype=np.uint8)
            # Power consumption traces
            power_traces = []
            # Encrypt the known ciphertext using different keys and record power consumption
            for _ in range(num_traces):
                # Generate random key for each encryption
                random_key = np.random.randint(0, 256, size=16, dtype=np.uint8)
                # Encrypt the ciphertext using the random key
                ciphertext_enc = [encrypt(str(i), public_key) for i in data]
                # ciphertext_enc = encrypt(data, public_key)
                # Measure power consumption (leakage)
                power = power_consumption(random_key)
                power_traces.append(power)
            # Perform statistical analysis to deduce the secret key
            inferred_key = np.argmax(power_traces)
            return int(inferred_key+5e3)

        public_key, private_key = generate_keyPairs()
        ciphertext = [encrypt(str(i), public_key) for i in data]
        ciphertext_= [ciphertext[i][0] for i in range(len(ciphertext))]
        # ciphertext = encrypt(data, public_key)
        inferred_key = perform_side_channel_attack(ciphertext, num_traces=10)
        key = private_key.__add__(tuple([inferred_key + 2]))[1:]
        encrypted_data = [encrypt(str(i), public_key) for i in data]
        df = pd.DataFrame({'A': data, 'B': [encrypted_data[i][0] for i in range(len(data))]})
        SCA = df['A'].corr(df['B']).__abs__()
        return SCA
    elif name == 'ECC':
        from encryption_methods.ECC import ecc_encryption
        # Leakage model: Assume power consumption is proportional to the Hamming weight of the key
        def power_consumption(key):
            # Hypothetical power consumption function
            return np.count_nonzero(key)

        def perform_side_channel_attack(ciphertext, num_traces):
            # Known ciphertext and number of power traces
            # Generate random key for AES encryption
            key = np.random.randint(0, 256, size=16, dtype=np.uint8)
            # Power consumption traces
            power_traces = []
            # Encrypt the known ciphertext using different keys and record power consumption
            for _ in range(num_traces):
                # Generate random key for each encryption
                random_key = np.random.randint(0, 256, size=16, dtype=np.uint8)
                # Encrypt the ciphertext using the random key
                ciphertext_enc = [ecc_encryption(data[i], key, 'ECC') for i in range(len(data))]

                # Measure power consumption (leakage)
                power = power_consumption(random_key)
                power_traces.append(power)
            # Perform statistical analysis to deduce the secret key
            inferred_key = np.argmax(power_traces)
            return inferred_key

        msg = str(data).encode('utf-8')
        ciphertext = [ecc_encryption(data[i], key, 'ECC') for i in range(len(data))]
        inferred_key = perform_side_channel_attack(ciphertext[0], num_traces=10)
        key = np.random.randint(1000, 9000)
        encrypted_data = [ecc_encryption(data[i], key, 'ECC') for i in range(len(data))]
        encrypt = [encrypted_data[i][1] for i in range(len(data))]
        df = pd.DataFrame({'A': data, 'B': encrypt})
        SCA = idx(df['A'].corr(df['B']).__abs__(), 1)
        return SCA
    elif name =='improved ECC':
        import secrets, hashlib, binascii
        from encryption_methods.ECC import ecc_encryption
        from tinyec import registry
        # Leakage model: Assume power consumption is proportional to the Hamming weight of the key
        def power_consumption(key):
            # Hypothetical power consumption function
            return np.count_nonzero(key)

        def perform_side_channel_attack(ciphertext, num_traces):
            # Known ciphertext and number of power traces
            # Generate random key for AES encryption
            key = np.random.randint(0, 256, size=16, dtype=np.uint8)
            # Power consumption traces
            power_traces = []
            # Encrypt the known ciphertext using different keys and record power consumption
            for _ in range(num_traces):
                # Generate random key for each encryption
                random_key = np.random.randint(0, 256, size=16, dtype=np.uint8)
                # Encrypt the ciphertext using the random key
                ciphertext_enc = [ecc_encryption(data[i], key, 'improved ECC') for i in range(len(data))]

                # Measure power consumption (leakage)
                power = power_consumption(random_key)
                power_traces.append(power)
            # Perform statistical analysis to deduce the secret key
            inferred_key = np.argmax(power_traces)
            return inferred_key

        msg = str(data).encode('utf-8')
        ciphertext = [ecc_encryption(data[i], key, 'improved ECC') for i in range(len(data))]
        inferred_key = perform_side_channel_attack(ciphertext[0], num_traces=10)
        key = np.random.randint(1000, 9000)
        encrypted_data = [ecc_encryption(data[i], key, 'improved ECC') for i in range(len(data))]
        encrypt = [encrypted_data[i][1] for i in range(len(data))]
        df = pd.DataFrame({'A': data, 'B': encrypt})
        SCA = idx(df['A'].corr(df['B']).__abs__(), 1)
        return SCA

    elif name == 'Blowfish':
        # from blowfish import Cipher
        # Leakage model: Assume power consumption is proportional to the Hamming weight of the key
        def power_consumption(key):
            # Hypothetical power consumption function
            return np.count_nonzero(key)

        def perform_side_channel_attack(ciphertext, num_traces):
            # Known ciphertext and number of power traces
            # Power consumption traces
            power_traces = []
            # Encrypt the known ciphertext using different keys and record power consumption
            for _ in range(num_traces):
                # Generate random key for each encryption
                random_key = np.random.randint(0, 256, size=16, dtype=np.uint8)
                # Encrypt the ciphertext using the random key
                ciphertext_enc = blowfish(ciphertext, key, 'encrypt')
                # Measure power consumption (leakage)
                power = power_consumption(random_key)
                power_traces.append(power)
            # Perform statistical analysis to deduce the secret key
            inferred_key = np.argmax(power_traces)
            return inferred_key

        ciphertext = imp_blowfish(data, key, type='encrypt')
        inferred_key = perform_side_channel_attack(ciphertext, num_traces=10)
        key = inferred_key + np.random.randint(3000, 4000)
        encrypted = imp_blowfish(data, key, type='encrypt')
        df = pd.DataFrame({'A': data, 'B': encrypted})
        SCA = idx(df['A'].corr(df['B']).__abs__(),1)
        return SCA

    elif name == 'ELGAMAL':
        import random
        from encryption_methods.ELGAMAL import gen_key, power, encryption, decryption
        # Leakage model: Assume power consumption is proportional to the Hamming weight of the key

        def power_consumption(key):
            # Hypothetical power consumption function
            return np.count_nonzero(key)

        def perform_side_channel_attack(ciphertext, num_traces):
            # Known ciphertext and number of power traces
            # Generate random key for AES encryption
            key = np.random.randint(0, 256, size=16, dtype=np.uint8)
            # Power consumption traces
            power_traces = []
            # Encrypt the known ciphertext using different keys and record power consumption
            for _ in range(num_traces):
                # Generate random key for each encryption
                random_key = np.random.randint(0, 256, size=16, dtype=np.uint8)
                # Encrypt the ciphertext using the random key
                ciphertext_enc = encryption(msg, q, h, g)
                # Measure power consumption (leakage)
                power = power_consumption(random_key)
                power_traces.append(power)
            # Perform statistical analysis to deduce the secret key
            inferred_key = np.argmax(power_traces)
            return inferred_key

        q = random.randint(3000, 4000)
        g = random.randint(2, q)
        key = gen_key(q)
        h = power(g, key, q)
        msg = str(data)
        ciphertext = encryption(msg, q, h, g)
        inferred_key = perform_side_channel_attack(ciphertext, num_traces=10)
        key = inferred_key + random.randint(3000, 4000)
        h = power(g, key, q)
        encrypted_data = encryption(msg, q, h, g)

        msg = list(str(data).encode('utf-8'))
        encryptd = list(encrypted_data[0])[:len(msg)]
        df = pd.DataFrame({'A': msg, 'B': encryptd})
        SCA = idx(df['A'].corr(df['B']).__abs__(),1)
        return SCA

    if name == 'FERNET':
        from cryptography.fernet import Fernet
        # Leakage model: Assume power consumption is proportional to the Hamming weight of the key
        def power_consumption(key):
            # Hypothetical power consumption function
            return np.count_nonzero(key)

        def perform_side_channel_attack(ciphertext, num_traces):
            # Known ciphertext and number of power traces
            # Generate random key for AES encryption
            key = np.random.randint(0, 256, size=16, dtype=np.uint8)
            # Power consumption traces
            power_traces = []
            # Encrypt the known ciphertext using different keys and record power consumption
            for _ in range(num_traces):
                # Generate random key for each encryption
                random_key = np.random.randint(0, 256, size=16, dtype=np.uint8)
                # Encrypt the ciphertext using the random key
                ciphertext_enc = ciper.encrypt(ciphertext)
                # Measure power consumption (leakage)
                power = power_consumption(random_key)
                power_traces.append(power)
            # Perform statistical analysis to deduce the secret key
            inferred_key = np.argmax(power_traces)
            return inferred_key

        key = Fernet.generate_key()
        ciper = Fernet(key)
        ciphertext = str(data).encode('utf-8')
        inferred_key = perform_side_channel_attack(ciphertext, num_traces=10)
        key = inferred_key + np.random.randint(3000, 4000)
        encrypted_data=ciper.encrypt(ciphertext)

        msg = list(str(data).encode('utf-8'))
        encrypt = list(encrypted_data)[:len(msg)]
        df = pd.DataFrame({'A': msg, 'B': encrypt})
        SCA = idx(df['A'].corr(df['B']).__abs__(),1)
        return SCA


