

# ---------------import all packages ------------------#

import cv2,os
import warnings,sys,os
if not sys.warnoptions:
    warnings.simplefilter("ignore")
    os.environ["PYTHONWARNINGS"] = "ignore" # Also affect subprocesses
import os
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '2'
import logging
logging.getLogger('tensorflow').disabled = True
import warnings
warnings.filterwarnings("ignore")
from warnings import simplefilter
from sklearn.exceptions import ConvergenceWarning
simplefilter("ignore", category=ConvergenceWarning)
rn,val=0,1000
import pandas as pd,numpy as np,math,re,matplotlib.pyplot as plt,pywt
# from scipy import stats
# from scipy.io import loadmat
from other.root import *
from other.Confusion_matrix import *
# from tensorflow.keras.layers import Layer
from tensorflow.keras import layers, models,Model
import tensorflow as tf
from sklearn.model_selection import train_test_split
from tensorflow.keras.layers import Convolution2D,Conv2D,MaxPooling2D,Conv2D, MaxPool2D, GlobalAveragePooling2D, Dropout
from tensorflow.keras.layers import GlobalMaxPool2D,Bidirectional, GRU,Reshape,Flatten,Concatenate, Add, Input, Dense, Layer,SimpleRNN
# from tensorflow.keras.models import Model
from proposed_QNN import QNN
from tensorflow.keras.models import Sequential
from  blowfishAlgorithm import conv_blowfish


def bigru_(X_train, Y_train, X_test, Y_test, db):
    # fix random seed for reproducibility
    np.random.seed(7)
    # load the dataset but only keep the top n words, zero the rest
    top_words, n = 5000, 2
    train_X = X_train.reshape(-1, X_train.shape[1], 1)
    test_X = X_test.reshape(-1, X_train.shape[1], 1)
    train_X = train_X.astype('float32')
    test_X = test_X.astype('float32')
    train_X = train_X / train_X.max()
    test_X = test_X / train_X.max()
    # Change the labels from categorical to one-hot encoding
    train_Y = tf.keras.utils.to_categorical(Y_train)
    test_Y = tf.keras.utils.to_categorical(Y_test)
    Lab = np.concatenate((Y_train, Y_test))
    # Final evaluation of the model
    model = Sequential()
    model.add(Bidirectional(GRU(124, return_sequences=True), input_shape=(train_X.shape[1], train_X.shape[2])))
    model.add(Bidirectional(GRU(64)))
    model.add(Dropout(0.5))
    # number of features on the output
    model.add(Dropout(0.2))
    model.add(Dense(train_Y.shape[1], activation='softmax'))
    model.compile(loss='categorical_crossentropy', optimizer='adam', metrics=['accuracy'])
    model.summary()
    rnn_train = model.fit(train_X, train_Y, batch_size=128, epochs=ep, verbose=0)
    sv_weight = np.array(model.get_weights())  # save weights in a np.array of np.arrays

    y_predict = array(np.argmax(model.predict(test_X), axis=1), axis=[4, db])
    out, cm = multi_confu_matrix(Y_test, y_predict)
    return out, y_predict, cm[0], cm[1]




def c_alexnet_model(input_shape, num_classes):
        model = tf.keras.Sequential([
            # First Convolutional Layer
            tf.keras.layers.Conv2D(filters=96, kernel_size=(3, 3), strides=(1, 1), activation='relu',
                                   input_shape=input_shape),
            tf.keras.layers.BatchNormalization(),
            tf.keras.layers.MaxPool2D(pool_size=(3, 3), strides=(2, 2)),

            # Second Convolutional Layer
            tf.keras.layers.Conv2D(filters=256, kernel_size=(5, 5), strides=(1, 1), activation='relu', padding="same"),
            tf.keras.layers.BatchNormalization(),
            tf.keras.layers.MaxPool2D(pool_size=(3, 3), strides=(2, 2)),

            # Third Convolutional Layer
            tf.keras.layers.Conv2D(filters=384, kernel_size=(3, 3), strides=(1, 1), activation='relu', padding="same"),
            tf.keras.layers.BatchNormalization(),

            # Fourth Convolutional Layer
            tf.keras.layers.Conv2D(filters=384, kernel_size=(3, 3), strides=(1, 1), activation='relu', padding="same"),
            tf.keras.layers.BatchNormalization(),

            # Fifth Convolutional Layer
            tf.keras.layers.Conv2D(filters=256, kernel_size=(3, 3), strides=(1, 1), activation='relu', padding="same"),
            tf.keras.layers.BatchNormalization(),
            tf.keras.layers.MaxPool2D(pool_size=(3, 3), strides=(2, 2)),
            # Flatten the CNN output
            tf.keras.layers.Flatten(),

            # Fully Connected Layers
            tf.keras.layers.Dense(4096, activation='relu'),
            tf.keras.layers.Dropout(0.5),

            tf.keras.layers.Dense(4096, activation='relu'),
            tf.keras.layers.Dropout(0.5),

            tf.keras.layers.Dense(num_classes, activation='softmax')
        ])

        return model


def reshape_(data):
    # Convert the data to the appropriate data type (e.g., uint8)
    data_uint8 = (data * 255).astype(np.uint8)
    # Reshape and resize the data
    resized_data = np.zeros((len(data), 32, 32, 1), dtype=np.uint8)
    for i in range(len(data_uint8)):
        img = data_uint8[i].reshape(1, data_uint8.shape[1])  # Reshape each feature for processing
        img_resized = cv2.resize(img, (32, 32))  # Resize the feature to the desired shape
        img_resized_3d = np.repeat(img_resized[:, :, np.newaxis], 1, axis=2)  # Convert to 3 channels
        resized_data[i] = img_resized_3d  # Assign the resized image to the corresponding index in the new array
    return resized_data


def alexnet_(x_train, y_train, x_test, y_test, db):
        print("\n alexnet Model")
        ln = len(set(y_train.flatten()))

        x_train = reshape_(x_train)
        x_test = reshape_(x_test)
        input_shape_ = (32, 32, 1)
        y_train = tf.keras.utils.to_categorical(y_train)
        # y_test = tf.keras.utils.to_categorical(y_test)

        model = c_alexnet_model(input_shape_, ln)
        # Compile the model
        model.compile(optimizer='adam',
                      loss='categorical_crossentropy',
                      metrics=['accuracy'])
        print(model.summary())
        # Train the model
        model.fit(x_train, y_train, epochs=ep, batch_size=64, validation_split=0.2, verbose=0)
        ypred = model.predict(x_test)
        y_predict = array(np.argmax(ypred, axis=1),axis=[2,db])
        out, cm = multi_confu_matrix(y_test, y_predict, l, m)
        return out, y_predict, cm[0], cm[1]


def ghostnet_(x_train, y_train, x_test, y_test, db):
    import tensorflow as tf
    from tensorflow.keras.layers import Conv2D, DepthwiseConv2D, BatchNormalization, Activation, Add, \
        GlobalAveragePooling2D, Dense, Dropout, ReLU, Multiply
    from tensorflow.keras.models import Model

    def make_divisible(v, divisor, min_value=None):
        """
        Ensure the number of channels is divisible by a specified divisor.
        """
        if min_value is None:
            min_value = divisor
        new_v = max(min_value, int(v + divisor / 2) // divisor * divisor)
        if new_v < 0.9 * v:
            new_v += divisor
        return new_v

    class GhostModule(tf.keras.layers.Layer):
        def __init__(self, out_chs, ratio=2, kernel_size=3, activation='relu', **kwargs):
            """
            Ghost Module implementation
            """
            super(GhostModule, self).__init__(**kwargs)
            self.out_chs = out_chs
            self.ratio = ratio
            self.primary_chs = make_divisible(out_chs / ratio, 4)
            self.kernel_size = kernel_size
            self.activation = activation

            # Primary convolution
            self.primary_conv = Conv2D(self.primary_chs, kernel_size=1, strides=1, padding='same', use_bias=False)
            self.primary_bn = BatchNormalization()
            self.primary_act = Activation(self.activation)

            # Cheap operation
            self.cheap_conv = DepthwiseConv2D(kernel_size=self.kernel_size, strides=1, padding='same', use_bias=False)
            self.cheap_bn = BatchNormalization()

        def call(self, inputs):
            # Primary convolution path
            x_primary = self.primary_conv(inputs)
            x_primary = self.primary_bn(x_primary)
            x_primary = self.primary_act(x_primary)

            # Cheap operation path
            x_cheap = self.cheap_conv(x_primary)
            x_cheap = self.cheap_bn(x_cheap)

            # Concatenate
            return tf.concat([x_primary, x_cheap], axis=-1)

    class SqueezeExcite(tf.keras.layers.Layer):
        def __init__(self, in_chs, se_ratio=0.25, **kwargs):
            """
            Squeeze-and-Excitation block
            """
            super(SqueezeExcite, self).__init__(**kwargs)
            reduced_chs = max(1, int(in_chs * se_ratio))
            self.global_pool = GlobalAveragePooling2D()
            self.fc1 = Dense(reduced_chs, activation='relu')
            self.fc2 = Dense(in_chs, activation='sigmoid')

        def call(self, inputs):
            se = self.global_pool(inputs)
            se = self.fc1(se)
            se = self.fc2(se)
            return Multiply()([inputs, se])

    class GhostBottleneck(tf.keras.layers.Layer):
        def __init__(self, in_chs, mid_chs, out_chs, dw_kernel_size=3, stride=1, se_ratio=0, **kwargs):
            """
            Ghost Bottleneck block
            """
            super(GhostBottleneck, self).__init__(**kwargs)
            self.stride = stride

            # First GhostModule
            self.ghost1 = GhostModule(mid_chs)

            # Depthwise convolution (if stride > 1)
            if stride > 1:
                self.dw_conv = DepthwiseConv2D(kernel_size=dw_kernel_size, strides=stride, padding='same',
                                               use_bias=False)
                self.dw_bn = BatchNormalization()
            else:
                self.dw_conv = None

            # SE block (if se_ratio > 0)
            self.se = SqueezeExcite(mid_chs, se_ratio) if se_ratio > 0 else None

            # Second GhostModule
            self.ghost2 = GhostModule(out_chs, activation=None)

            # Shortcut
            if stride == 1 and in_chs == out_chs:
                self.shortcut = lambda x: x
            else:
                self.shortcut = tf.keras.Sequential([
                    DepthwiseConv2D(kernel_size=dw_kernel_size, strides=stride, padding='same', use_bias=False),
                    BatchNormalization(),
                    Conv2D(out_chs, kernel_size=1, strides=1, padding='same', use_bias=False),
                    BatchNormalization(),
                ])

        def call(self, inputs):
            # First Ghost module
            x = self.ghost1(inputs)

            # Depthwise convolution
            if self.dw_conv:
                x = self.dw_conv(x)
                x = self.dw_bn(x)

            # Squeeze-and-Excitation
            if self.se:
                x = self.se(x)

            # Second Ghost module
            x = self.ghost2(x)

            # Shortcut connection
            shortcut = self.shortcut(inputs)
            return Add()([x, shortcut])

    def GhostNet(cfgs, num_classes=1000, width=1.0, dropout=0.2):
        """
        GhostNet Model
        """
        inputs = tf.keras.Input(shape=(32, 32, 3))
        output_ch = make_divisible(16 * width, 4)

        # Stem layer
        x = Conv2D(output_ch, kernel_size=3, strides=2, padding='same', use_bias=False)(inputs)
        x = BatchNormalization()(x)
        x = ReLU()(x)
        input_ch = output_ch

        # GhostBottleneck layers
        for stage_cfg in cfgs:
            for k, exp_size, c, se_ratio, s in stage_cfg:
                output_ch = make_divisible(c * width, 4)
                hidden_ch = make_divisible(exp_size * width, 4)
                x = GhostBottleneck(input_ch, hidden_ch, output_ch, dw_kernel_size=k, stride=s, se_ratio=se_ratio)(x)
                input_ch = output_ch

        # Final layers
        x = Conv2D(1280, kernel_size=1, strides=1, padding='same', use_bias=False)(x)
        x = BatchNormalization()(x)
        x = ReLU()(x)
        x = GlobalAveragePooling2D()(x)
        if dropout > 0:
            x = Dropout(dropout)(x)
        outputs = Dense(num_classes, activation='softmax')(x)

        return Model(inputs, outputs)

    cfgs = [
        # k, exp_size, c, se_ratio, s
        [[3, 16, 16, 0, 1]],
        [[3, 48, 24, 0, 2], [3, 72, 24, 0, 1]],
        [[5, 72, 40, 0.25, 2], [5, 120, 40, 0.25, 1]],
        # Add more configurations as needed
    ]
    ln = len(set(y_train.flatten()))

    model = GhostNet(cfgs, num_classes=ln, width=1.0, dropout=0.2)
    model.compile(loss='mse', optimizer='rmsprop', metrics=['mse'])
    # model.summary()
    X_trainn = np.resize(x_train, (len(x_train), 32, 32, 3))
    X_testt = np.resize(x_test, (len(x_test), 32, 32, 3))
    model.fit(X_trainn, y_train, epochs=ep, batch_size=100, validation_data=(X_testt, y_test), verbose=0)
    y_predict = array(np.argmax(model.predict(X_testt), axis=-1), axis=[3, db])
    out, cm = multi_confu_matrix(y_test, y_predict)
    return out, y_predict, cm[0], cm[1]



def qnn_(x_train, y_train, x_test, y_test, db):
    print('\n QNN Model')
    out = QNN.qnn_classify(x_train, y_train, x_test, y_test, db)
    return out[0], out[1], out[2], out[3]


def densenet_(X_train , y_train,X_test, y_test,db):
        Input ,compression= 1,0.1
        n = [0, 1]
        X_train = np.resize(X_train, (X_train.shape[0], 32, 32, 3))
        X_test = np.resize(X_test, (X_test.shape[0], 32, 32, 3))
        image_height, image_width, channel_size = X_train.shape[1], X_train.shape[2], X_train.shape[3]
        num_classes = len(np.unique(y_train))
        y_train = tf.keras.utils.to_categorical(y_train, num_classes)

        def denseblock(input, num_filter=12, dropout_rate=0.2):
            temp = input
            for _ in range(l):
                BatchNorm = layers.BatchNormalization()(temp)
                relu = layers.Activation('relu')(BatchNorm)

                Conv2D_3_3 = layers.Conv2D(int(num_filter * compression), (3, 3), use_bias=False, padding='same')(relu)
                if dropout_rate > 0:
                    Conv2D_3_3 = layers.Dropout(dropout_rate)(Conv2D_3_3)
                concat = layers.Concatenate(axis=-1)([temp, Conv2D_3_3])
                temp = concat
            return temp

        ## transition Blosck
        def transition(input, num_filter=12, dropout_rate=0.2):
            BatchNorm = layers.BatchNormalization()(input)
            relu = layers.Activation('relu')(BatchNorm)
            Conv2D_BottleNeck = layers.Conv2D(int(num_filter * compression), (1, 1), use_bias=False, padding='same')(
                relu)
            if dropout_rate > 0:
                Conv2D_BottleNeck = layers.Dropout(dropout_rate)(Conv2D_BottleNeck)
            avg = layers.AveragePooling2D(pool_size=(2, 2))(Conv2D_BottleNeck)
            return avg

        def concatenate(inputs, axis=-1, shape=None, **kwargs):
            """Functional interface to the `Concatenate` layer.

          >>> x = np.arange(20).reshape(2, 2, 5)
          >>> print(x)
          [[[ 0  1  2  3  4]
            [ 5  6  7  8  9]]
           [[10 11 12 13 14]
            [15 16 17 18 19]]]
          >>> y = np.arange(20, 30).reshape(2, 1, 5)
          >>> print(y)
          [[[20 21 22 23 24]]
           [[25 26 27 28 29]]]
          >>> tf.keras.layers.concatenate([x, y],
          ...                             axis=1)
          <tf.Tensor: shape=(2, 3, 5), dtype=int64, numpy=
          array([[[ 0,  1,  2,  3,  4],
                [ 5,  6,  7,  8,  9],
                [20, 21, 22, 23, 24]],
               [[10, 11, 12, 13, 14],
                [15, 16, 17, 18, 19],
                [25, 26, 27, 28, 29]]])>

          Args:
              inputs: A list of input tensors (at least 2).
              axis: Concatenation axis.
              **kwargs: Standard layer keyword arguments.

          Returns:
              A tensor, the concatenation of the inputs alongside axis `axis`.
          """
            return Concatenate(axis=axis, **kwargs)(inputs), shape

        # output layer
        def output_layer(input):
            # updation
            BatchNorm = layers.BatchNormalization()(input)
            relu = layers.Activation('relu')(BatchNorm)
            global_average_pooling = GlobalAveragePooling2D()(relu)  # global average pooling
            global_max_pooling = GlobalMaxPool2D()(relu)  # global max pooling
            concat_lay = concatenate([global_average_pooling, global_max_pooling], shape=relu)[Input]
            AvgPooling = layers.AveragePooling2D(pool_size=(2, 2))(concat_lay)
            flat = layers.Flatten()(AvgPooling)
            output = layers.Dense(num_classes, activation='softmax')(flat)
            return output

        l = 7
        input = layers.Input(shape=(image_height, image_width, channel_size,))
        First_Conv2D = layers.Conv2D(30, (3, 3), use_bias=False, padding='same')(input)

        First_Block = denseblock(First_Conv2D, 30, 0.5)
        First_Transition = transition(First_Block, 30, 0.5)
        Last_Block = denseblock(First_Transition, 30, 0.5)
        output = output_layer(Last_Block)

        model = Model(inputs=[input], outputs=[output])

        # determine Loss function and Optimizer
        model.compile(loss='categorical_crossentropy', optimizer='Adam', metrics=['accuracy'])

        from keras.preprocessing.image import ImageDataGenerator
        datagen = ImageDataGenerator(height_shift_range=0.1, width_shift_range=0.1, shear_range=0.2, zoom_range=0.2,
                                     horizontal_flip=True)
        datagen.fit(X_train)
        data = datagen.flow(x=X_train, y=y_train, batch_size=50)
        step_size = X_train.shape[0] // 10
        y_predict = array(np.argmax(model.predict(X_test), axis=-1), axis=[2, db])
        out, cm = multi_confu_matrix(y_test, y_predict, ll, mm)
        return out, y_predict, cm[0], cm[1]



def full_analysis_intrusion_detection():
    db=1
    ########## read kdd cup big database #########
    def inputdata_read_feat_extract():
        if rn is True:
            # reading big data
            dataset = pd.read_excel('Dataset KDD Cup 1999//dataset_corrected.xlsx')
            print('dataset size',dataset.shape)


            # array(['normal.', 'snmpgetattack.', 'named.', 'xlock.', 'smurf.','ipsweep.', 'multihop.', 'xsnoop.', 'sendmail.', 'guess_passwd.', 'saint.', 'buffer_overflow.', 'portsweep.', 'pod.', 'apache2.',
             #        'phf.', 'udpstorm.', 'warezmaster.', 'perl.', 'satan.', 'xterm.',     'mscan.', 'processtable.', 'ps.', 'nmap.', 'rootkit.', 'neptune.',   'loadmodule.', 'imap.', 'back.', 'httptunnel.', 'worm.','mailbomb.', 'ftp_write.', 'teardrop.', 'land.', 'sqlattack.',     'snmpguess.'], dtype=object)
            database = dataset
            f_data=database.copy()
            f_data.iloc[:,1]= f_data.iloc[:,1].factorize()[0]
            f_data.iloc[:,2]= f_data.iloc[:,2].factorize()[0]
            f_data.iloc[:,3]= f_data.iloc[:,3].factorize()[0]
            f_data.iloc[:,-1]= f_data.iloc[:,-1].factorize()[0]
            database=f_data
            name_unq =np.unique(dataset.iloc[:, -1]) # 38

            unq_tar = np.unique(f_data.iloc[:,-1]) #0=normal,1=snmpgetattack,2=smurf,3=guess_passwd,4=satan,5=mscan [60592,7741,164091,4367,1634,1050]
            tmp_data, tmp_tar = [], []
            kt=0
            for tt in range(len(unq_tar)):
                 file1 = database[database.iloc[:, -1] == tt][:val].values
                 if len(file1)==val:
                     tmp_data.append(file1)
                     tmp_tar.append(np.ones(len(file1)) * kt)
                     kt+=1
            tot_feat = np.concatenate((tmp_data[0], tmp_data[1], tmp_data[2], tmp_data[3],tmp_data[4],tmp_data[5]))
            tot_lab = np.concatenate((tmp_tar[0], tmp_tar[1], tmp_tar[2], tmp_tar[3], tmp_tar[4], tmp_tar[5]))

            np.save('saved data/data',tot_feat)
            np.save('saved data/lab',tot_lab)
        data = np.load('saved data/data.npy')
        Label = np.load('saved data/lab.npy')

        return data,Label

    data,label = inputdata_read_feat_extract()


    def prop_lb(x_train, x_test, y_train, y_test, db):

        print('\nimproved QNN Model')
        y_predict = QNN.improved_QNN(x_train, y_train, x_test, y_test, db)

        #==========secure data transmission========
        normal_data = np.where(y_predict==0)[0]
        data = x_train[normal_data]
        # np.save('saved data/secure data',data)

        ####### encryption ######
        msg = np.round(np.array(data)).astype('int').tolist()
        np.save('saved data/o_pt', msg)
        # encryption #
        key = 16
        en = conv_blowfish(msg[0], 'encrypt', key)
        print(en)
        de = conv_blowfish(en, 'decrypt', 16)
        return y_predict



    def Testing_process(feat, label, db):
        def comp(X_train, X_test, Y_train, Y_test, db):

            pred = [bigru_, alexnet_, densenet_, ghostnet_, qnn_]
            pos = len(pred)
            lp = np.load('pre_evaluated/tp.npy')
            pred_out = []
            for i in range(0, pos):
                print('lp=' + str(lp) + '_method=' + str(i))
                out, y_pred, cm, ttn = pred[i](X_train, Y_train, X_test, Y_test, db)
                pred_out.append(y_pred)
            return pred_out

        def metrices_(pred, Y_test):
            out = multi_confu_matrix(Y_test, pred)
            return out

        def method(X_train, X_test, Y_train, Y_test):
            vv = []
            vv.extend(comp(X_train, X_test, Y_train, Y_test, db))
            vv.append(prop_lb(X_train, X_test, Y_train, Y_test, db))
            return vv

        learn_percent, learning_percentage = [0.6, 0.7, 0.8, 0.9], ['60', '70', '80', '90']
        for lp, lpstr in zip(learn_percent, learning_percentage):
            # feat = feat / np.max(feat)
            X_train, X_test, Y_train, Y_test = train_test_split(feat, label, train_size=lp, random_state=0)
            np.save(f'pre_evaluated/Actual-' + str(lpstr) + str(db), Y_test)
            np.save('pre_evaluated/Y_test', Y_test)
            np.save('pre_evaluated/tp', lp)
            pred_va = np.array(method(X_train, X_test, Y_train, Y_test))
            np.save('pre_evaluated/Predicted-' + str(lpstr) + str(db), pred_va)
            out = np.array([metrices_(pre, Y_test) for idx, pre in enumerate(pred_va)])
            result_ = np.array([out[i][0] for i in range(len(out))])
            TPTN = np.array([out[i][1][0] for i in range(len(out))])
            CM = np.array([out[i][1][1] for i in range(len(out))])
            # bigru_, alexnet_, densenet_, ghostnet_, qnn_
            clmn = ['BIGRU', 'Alexnet', 'Densenet', 'ghostnet', 'QNN', 'PROPOSED']
            indx = ['accuracy', 'sensitivity', 'specificity', 'precision', 'f_measure', 'mcc', 'npv', 'fpr', 'fnr']
            globals()['df' + lpstr] = pd.DataFrame(result_.transpose(), columns=clmn, index=indx)
            indx1 = ['TP', 'TN', 'FP', 'FN']
            globals()['df_' + lpstr] = pd.DataFrame(TPTN.transpose(), columns=clmn, index=indx1)
            if rn:np.save('pre_evaluated/cm-' + str(lpstr) + str(db), CM)
        key = ['60', '70', '80', '90']
        frames = [df_60, df_70, df_80, df_90]
        df1 = pd.concat(frames, keys=key, axis=0)
        if rn:df1.to_csv(f'pre_evaluated/TP_TN-' + str(db) + '.csv')
        key = ['60', '70', '80', '90']
        frames = [df60, df70, df80, df90]
        df1 = pd.concat(frames, keys=key, axis=0)
        if rn:df1.to_csv(f'pre_evaluated/Performance-' + str(db) + '.csv')

    Testing_process(data, label, db)

    if rn:
        from Comparisions import Attack_analysis
        nonattack_data = np.load('saved data/secure data'+'.npy')
        Attack_analysis(nonattack_data)






tt=1
from other import popup
VVV=popup.PopupYesNo(' ')
if (VVV == "Full analysis + Plots"):
    # result template #
    full_analysis_intrusion_detection() # load all training percentage result
    plotresult()
    plt.show()
else:
    plotresult()# plot the graph
    plt.show()



# full_analysis_intrusion_detection()
# plotresult()
