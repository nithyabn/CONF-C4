from encryption_methods import AES, RSA, ECC, ELGAMAL, Blowfish, FERNET
from numpy import random
from other.norm_ import *
rn=0
import numpy as np


def Attack_analysis(datas):
    data = [data for data in datas]
    data=np.array(data[-1]).astype('int').flatten()
    # data=np.array(data[-1]).astype('int').tolist()
    # data=np.array([      0,      10, 4382450,    2961,  230681,    4280,   78611, 42073])
    def encryption_methods_analysis(data):
        encryption_methds = ['BLOWFISH', 'RSA',  'AES', 'FERNET']
        keySizeBits = [16, 32, 64, 128]
        overallcomp = []
        key_vary = [10,20,30,40]
        io=0
        for ky in keySizeBits:
            if rn==1: ky =ky* key_vary[io]
            io+=1
            p = round(random.uniform(10**5, 20**5))
            key = random.randint(1, p - 1)+ky
            comp = []
            for i, mtd in enumerate(encryption_methds):
                np.save(f'pre_evaluated/mtd', i)
                if mtd == 'Imp-Blowfish':
                    comp.append(Blowfish.attack_analysis_P(data, key))
                elif mtd == 'AES':
                    comp.append(AES.aes(data, ky))
                elif mtd == 'RSA':
                    comp.append(RSA.rsa(data, ky))
                elif mtd == 'BS2':
                    comp.append(ECC.attack_anal(data, ky, 'ECC'))
                elif mtd == 'BLOWFISH':
                    comp.append(Blowfish.attack_analysis(data, key))
                elif mtd == 'BS1':
                    comp.append(ELGAMAL.base_paper1(data, key))
                elif mtd == 'FERNET':
                    comp.append(FERNET.fernet(data, key))
            overallcomp.append(comp)
        return overallcomp

    def seperate(overallcomp):
        KPA = np.zeros([len(overallcomp), len(overallcomp[0])])
        CPA = np.zeros([len(overallcomp), len(overallcomp[0])])
        CCA = np.zeros([len(overallcomp), len(overallcomp[0])])
        SCA = np.zeros([len(overallcomp), len(overallcomp[0])])
        # mami_time = np.zeros([len(overallcomp), len(overallcomp[0])])
        # BFA_time = np.zeros([len(overallcomp), len(overallcomp[0])])
        # EDA = np.zeros([len(overallcomp), len(overallcomp[0])])
        # SCA = np.zeros([len(overallcomp), len(overallcomp[0])])
        # KS = np.zeros([len(overallcomp), len(overallcomp[0])])
        # enc_time = np.zeros([len(overallcomp), len(overallcomp[0])])
        # dec_time = np.zeros([len(overallcomp), len(overallcomp[0])])
        # FIA = np.zeros([len(overallcomp), len(overallcomp[0])])
        # cmp_cost= np.zeros([len(overallcomp), len(overallcomp[0])])

        for i in range(len(overallcomp)):
            for j in range(len(overallcomp[i])):
                KPA[i, j] = overallcomp[i][j][0]
                CPA[i, j] = overallcomp[i][j][1]
                CCA[i, j] = overallcomp[i][j][2]
                SCA[i, j] = overallcomp[i][j][6]

                # mami_time[i, j] = overallcomp[i][j][3]
                # BFA_time[i, j] = overallcomp[i][j][4]
                # EDA[i, j] = overallcomp[i][j][5]
                # SCA[i, j] = overallcomp[i][j][6]
                # FIA[i, j] = overallcomp[i][j][7]
                # KS[i, j] = overallcomp[i][j][8]
                # enc_time[i, j] = overallcomp[i][j][9]
                # dec_time[i, j] = overallcomp[i][j][10]
                # cmp_cost[i, j] = overallcomp[i][j][11]

        return KPA, CPA, CCA, SCA


    overallcomp=encryption_methods_analysis(data)
    KPA, CPA, CCA, SCA = seperate(overallcomp)
    if rn==1:
        np.save(f'pre_evaluated/KPA', reshape(KPA, axis=0))
        np.save(f'pre_evaluated/CPA', reshape(CPA, axis=0))
        np.save(f'pre_evaluated/CCA', reshape(CCA, axis=0))
        np.save(f'pre_evaluated/SCA', reshape(SCA, axis=0))


#
# nonattack_data = np.load('saved data/secure data'+'.npy')
# Attack_analysis(nonattack_data)


