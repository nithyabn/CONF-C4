# !pip install -q pennylane           # QML library

import numpy as np
import tensorflow as tf
an=0
from random import shuffle as array
from tensorflow.keras.utils import to_categorical
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import LSTM, Dense, Dropout, Flatten, BatchNormalization, Activation,SimpleRNN
import numpy as np
from proposed_QNN import qnn_gen as qg
ep=1
from other.root import *
from other.Confusion_matrix import *
import tensorflow as tf
from tensorflow.keras import layers
from proposed_QNN import qnn_gen as qg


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


def improved_QNN(x_train, y_train, x_test, y_test, db):
    x_train = reshape_(x_train)
    x_test = reshape_(x_test)
    class Custom_W_HHSM_BN_layer(layers.Layer):
        def __init__(self, epsilon=1e-3, **kwargs):
            super(Custom_W_HHSM_BN_layer, self).__init__(**kwargs)
            self.epsilon = epsilon

        def build(self, input_shape):
            # Add trainable weight variables for this layer
            self.gamma = self.add_weight(name='gamma', shape=(input_shape[-1],),
                                         initializer='ones', trainable=True)
            self.beta = self.add_weight(name='beta', shape=(input_shape[-1],),
                                        initializer='zeros', trainable=True)

            # Additional weights for advanced computations (optional, if required by logic)
            self.W = self.add_weight(name='weight', shape=(input_shape[-1], 1),
                                     initializer='random_normal', trainable=True)
            self.B = self.add_weight(name='bias', shape=(input_shape[1], 1),
                                     initializer='zeros', trainable=True)
            super(Custom_W_HHSM_BN_layer, self).build(input_shape)  # Call the base class's build method

        def call(self, x):
            # Compute mean and variance along the last axis
            mean, variance = tf.nn.moments(x, axes=-1, keepdims=True)

            wmax,wmin=0.9,0.4

            # Use tf.where for element-wise conditional logic
            # Correctly handle if, elif, and else using nested tf.where
            f1 = tf.where(x < -1, -1.0,  # If x < -1, f1 = -1
                          tf.where(x <= 1,(x + (tf.math.exp(x) / tf.reduce_sum(tf.math.exp(x), axis=-1, keepdims=True))) / 2.0, # Elif x <= 1
                                   1.0))  # Else (x > 1), f1 = 1

            fx = wmax * (1 - tf.math.log(1 + tf.math.exp(f1))) + wmin * (tf.math.log(1 + tf.math.exp(-f1)))
            x_normalized = ((x - mean) / tf.sqrt(variance + self.epsilon)) * fx

            return  x_normalized


    def phase1(input_tensor):
        """Phase 1 of the network."""
        x = tf.keras.layers.Conv2D(32, (3, 3), activation=None, padding='same')(
            input_tensor)  # Example: 32 filters, 3x3 kernel
        x = tf.keras.layers.BatchNormalization()(x)
        x = tf.keras.layers.Activation('tanh')(x)
        x = tf.keras.layers.AveragePooling2D((2, 2))(x)  # Example: 2x2 pooling

        x = Custom_W_HHSM_BN_layer()(x)

        return x

    def phase2(input_tensor):
        """Phase 2 of the network."""
        x = tf.keras.layers.Conv2D(32, (3, 3), activation=None, padding='same')(
            input_tensor)  # Example: 32 filters, 3x3 kernel
        x = tf.keras.layers.BatchNormalization()(x)
        x = tf.keras.layers.LeakyReLU(alpha=0.01)(x)  # Leaky ReLU with alpha=0.01
        x = tf.keras.layers.AveragePooling2D((2, 2))(x)  # Example: 2x2 pooling

        # Scale Dot Product (example implementation - you might need to adjust based on your specific needs)
        # Assuming 'x' has shape (batch_size, height, width, channels)
        # We'll compute a simplified self-attention-like scaling

        batch_size, height, width, channels = x.shape

        # Reshape for scale dot product
        q = tf.keras.layers.Reshape((height * width, channels))(x)
        k = tf.keras.layers.Reshape((height * width, channels))(x)
        v = tf.keras.layers.Reshape((height * width, channels))(x)

        attention_weights = tf.keras.layers.Attention()([q, k, v])
        scaled_output = tf.keras.layers.Reshape((height, width, channels))(attention_weights)

        return scaled_output

    ln = len(set(y_train.flatten()))

    # Example usage:
    input_tensor = tf.keras.Input(shape=(x_train.shape[1], x_train.shape[2], x_train.shape[3]))  # Example input shape (adjust as needed)

    x = phase1(input_tensor)
    x = phase2(x)
    x = phase1(x)

    # You can now add more layers (e.g., Flatten, Dense, etc.) to complete your model
    x = tf.keras.layers.Dense(128)(x)
    x = tf.keras.layers.Dropout(0.5)(x)
    x = tf.keras.layers.Flatten()(x)
    # x = tf.keras.layers.Dense(ln, activation='softmax')(x)  # Example output layer with 10 classes

    model = tf.keras.Model(inputs=input_tensor, outputs=x)



    # Assuming 'phase2' is the layer you want the output from
    intermediate_layer_output = model.output  # Get the output tensor of phase2
    # Create a new model that takes the original input and outputs the intermediate output
    intermediate_model = tf.keras.Model(inputs=input_tensor, outputs=intermediate_layer_output)
    # Now you can use intermediate_model to get the intermediate features
    intermediate_features = intermediate_model.predict(x_train)  # Or .predict(your_data)
    print(intermediate_features.shape)  # shape will be (number of samples, intermediate layer output shape)


    model.summary()
    print('\n Quantum NN')

    num_layers = 8                # Number of layers
    is_data_reduced = True        # Data is reduced to n classes
    reduced_classes = [1,2,3,7]   # Selected (and sorted) classes

    # Number of reduced classes
    reduced_num_classes = len(reduced_classes)
    x_train =np.concatenate((intermediate_features,intermediate_features),axis=1)
    x_test = np.concatenate((x_test, x_test), axis=1)
    n_qubits = 2 # Number of hidden neurons
    # All indexes
    def quantum_network():
        train_index_f = (y_train == -1)
        tests_index_f = (y_test  == -1)

        if is_data_reduced:
          # Filter indexes
          for n_class in reduced_classes:
            train_index_f   |= (y_train == n_class)
            tests_index_f   |= (y_test == n_class)

          num_classes_q = reduced_num_classes

        # New databases
        X_ends_pre = x_train[train_index_f]
        Y_ends_pre = y_train[train_index_f]

        X_tests_pre = x_test[tests_index_f]
        Y_tests_pre = y_test[tests_index_f]


        if is_data_reduced:
          # Change categories to their new range.
          # E.g. {0,...,9} -> {0,...,4}
          for i, k in enumerate(reduced_classes):
            Y_ends_pre[Y_ends_pre == k] = i
            Y_tests_pre[Y_tests_pre == k] = i

        latent_dim = 2 ** n_qubits    # Selected latent dimensions

        class qdnncoder(tf.keras.models.Model):
          def __init__(self, latent_dim):
            super(qdnncoder, self).__init__()
            self.latent_dim = latent_dim
            self.encoder = tf.keras.Sequential([
              tf.keras.layers.Flatten(name = "faltten_1"),
              tf.keras.layers.Dense(196, activation='relu', name = "dense_1"),
              tf.keras.layers.Dense(64, activation='relu', name = "dense_2"),
              tf.keras.layers.Dense(latent_dim, activation='sigmoid', name = "dense_3"),
            ])
            self.decoder = tf.keras.Sequential([
              tf.keras.layers.Dense(64, activation='relu', name = "dense_4"),
              tf.keras.layers.Dense(196, activation='relu', name = "dense_5"),
              tf.keras.layers.Dense(784, activation='relu', name = "dense_6"),
              tf.keras.layers.Reshape((28, 28), name = "reshape_1")
            ])

          def call(self, x):
            encoded = self.encoder(x)
            decoded = self.decoder(encoded)
            return decoded

        # Prepare and compile the model
        autoencoder = qdnncoder(latent_dim)
        autoencoder.compile(optimizer='adam', loss='mae', metrics=["accuracy"])

        # Train the model with the filtered data
        autoencoder.fit(X_ends_pre, X_ends_pre, epochs=1, shuffle=True, validation_data=(X_tests_pre, X_tests_pre))

        # Encode data with our new autoencoder
        QX_train = autoencoder.encoder(X_ends_pre).numpy()
        QX_test = autoencoder.encoder(X_tests_pre).numpy()

        # Change Y values to categorical
        QY_train = tf.keras.utils.to_categorical(Y_ends_pre, num_classes_q)
        QY_test = tf.keras.utils.to_categorical(Y_tests_pre, num_classes_q)


        output = tf.keras.layers.Dense(num_classes_q, activation='softmax', name = "dense_1")(QY_train)

        # Model creation
        model = tf.keras.Model(inputs=train_index_f, outputs=output, name="mnist_quantum_model")

        # Model compilation
        model.compile(
          loss='categorical_crossentropy',
          optimizer=tf.keras.optimizers.Adam(learning_rate=0.01) ,
          metrics=[tf.keras.metrics.CategoricalAccuracy()]
        )
        model.summary()
        # Train the model
        model.fit(QX_train, QY_train, epochs=1, batch_size=8, shuffle=True)
        model.evaluate(QX_test, QY_test, batch_size=16)

    feature_dim = 2 ** 4  # dimension
    Lab = np.concatenate((y_train, y_test))
    x_train = x_train[:, 0:feature_dim]
    x_test = x_test[:, 0:feature_dim]
    weights, n = np.array([1,2,3,4,5]), 1

    encoder = qg.BinaryPhaseEncoding(ancilla=True)
    model = qg.BinaryPerceptron(weights=weights)
    measurement = qg.ProbabilityThreshold(qubits=n_qubits,
                                          p_zero=False,
                                          threshold=0.3,
                                          labels=[0, 1, 2, 3, 4],
                                          observable=qg.Observable.X())

    full_circuit = qg.combine(x_train[0], encoder, model, measurement)
    # print(full_circuit)
    print('\n', model.circuit())
    pred = qg.run(x_test, encoder, model, y_test, measurement)
    return pred



    # # return multi_confu_matrix(y_test,pred,l,m)[1]
    #
    #
    # # Compile and train the model
    # model.compile(optimizer='adam', loss='categorical_crossentropy', metrics=['accuracy'])
    #
    # # Example training data (replace with your actual data)
    #
    # y_train = tf.keras.utils.to_categorical(y_train, num_classes=ln)  # One-hot encode labels
    #
    # model.fit(x_train, y_train, epochs=1,verbose=0)  # Example training
    # predictions = model.predict(x_test)  # For a single image
    # predictions =np.argmax(predictions,axis=1)
    # return predictions



def qnn_classify_C(x_train, y_train, x_test, y_test):
    print('\n Quantum NN')

    num_layers = 8                # Number of layers
    is_data_reduced = True        # Data is reduced to n classes
    reduced_classes = [1,2,3,7]   # Selected (and sorted) classes

    # Number of reduced classes
    reduced_num_classes = len(reduced_classes)
    x_train =np.concatenate((x_train,x_train),axis=1)
    x_test = np.concatenate((x_test, x_test), axis=1)
    n_qubits = 2 # Number of hidden neurons
    # All indexes
    def quantum_network():
        train_index_f = (y_train == -1)
        tests_index_f = (y_test  == -1)

        if is_data_reduced:
          # Filter indexes
          for n_class in reduced_classes:
            train_index_f   |= (y_train == n_class)
            tests_index_f   |= (y_test == n_class)

          num_classes_q = reduced_num_classes

        # New databases
        X_ends_pre = x_train[train_index_f]
        Y_ends_pre = y_train[train_index_f]

        X_tests_pre = x_test[tests_index_f]
        Y_tests_pre = y_test[tests_index_f]


        if is_data_reduced:
          # Change categories to their new range.
          # E.g. {0,...,9} -> {0,...,4}
          for i, k in enumerate(reduced_classes):
            Y_ends_pre[Y_ends_pre == k] = i
            Y_tests_pre[Y_tests_pre == k] = i

        latent_dim = 2 ** n_qubits    # Selected latent dimensions

        class qdnncoder(tf.keras.models.Model):
          def __init__(self, latent_dim):
            super(qdnncoder, self).__init__()
            self.latent_dim = latent_dim
            self.encoder = tf.keras.Sequential([
              tf.keras.layers.Flatten(name = "faltten_1"),
              tf.keras.layers.Dense(196, activation='relu', name = "dense_1"),
              tf.keras.layers.Dense(64, activation='relu', name = "dense_2"),
              tf.keras.layers.Dense(latent_dim, activation='sigmoid', name = "dense_3"),
            ])
            self.decoder = tf.keras.Sequential([
              tf.keras.layers.Dense(64, activation='relu', name = "dense_4"),
              tf.keras.layers.Dense(196, activation='relu', name = "dense_5"),
              tf.keras.layers.Dense(784, activation='relu', name = "dense_6"),
              tf.keras.layers.Reshape((28, 28), name = "reshape_1")
            ])

          def call(self, x):
            encoded = self.encoder(x)
            decoded = self.decoder(encoded)
            return decoded

        # Prepare and compile the model
        autoencoder = qdnncoder(latent_dim)
        autoencoder.compile(optimizer='adam', loss='mae', metrics=["accuracy"])

        # Train the model with the filtered data
        autoencoder.fit(X_ends_pre, X_ends_pre, epochs=1, shuffle=True, validation_data=(X_tests_pre, X_tests_pre))

        # Encode data with our new autoencoder
        QX_train = autoencoder.encoder(X_ends_pre).numpy()
        QX_test = autoencoder.encoder(X_tests_pre).numpy()

        # Change Y values to categorical
        QY_train = tf.keras.utils.to_categorical(Y_ends_pre, num_classes_q)
        QY_test = tf.keras.utils.to_categorical(Y_tests_pre, num_classes_q)

        import pennylane as qml
        from pennylane import numpy as p_np

        from pennylane.templates.state_preparations import MottonenStatePreparation
        from pennylane.templates.layers import StronglyEntanglingLayers

        dev = qml.device("default.qubit", wires=n_qubits)


        @qml.qnode(dev, diff_method='adjoint')
        def circuit(weights, inputs=None):
            ''' Quantum QVC Circuit'''

            # Splits need to be done through the tensorflow interface
            weights_each_layer = tf.split(weights, num_or_size_splits=num_layers, axis=0)

            # Input normalization
            inputs_1 = inputs / p_np.sqrt(max(p_np.sum(inputs ** 2, axis=-1), 0.001))

            for i, W in enumerate(weights):
                # Data re-uploading technique
                if i % 2 == 0:
                    MottonenStatePreparation(inputs_1, wires=range(n_qubits))

                # Neural network layer
                StronglyEntanglingLayers(weights_each_layer[i], wires=range(n_qubits))

            # Measurement return
            return [qml.expval(qml.PauliZ(i)) for i in range(n_qubits)]

        weight_shapes = {"weights": (num_layers,n_qubits,3)}

        # Model
        input_m = tf.keras.layers.Input(shape=(2 ** n_qubits,), name = "input_0")
        keras_1 = qml.qnn.KerasLayer(circuit, weight_shapes, output_dim=n_qubits, name = "keras_1")(input_m)
        output = tf.keras.layers.Dense(num_classes_q, activation='softmax', name = "dense_1")(keras_1)

        # Model creation
        model = tf.keras.Model(inputs=input_m, outputs=output, name="mnist_quantum_model")

        # Model compilation
        model.compile(
          loss='categorical_crossentropy',
          optimizer=tf.keras.optimizers.Adam(learning_rate=0.01) ,
          metrics=[tf.keras.metrics.CategoricalAccuracy()]
        )
        model.summary()
        # Train the model
        model.fit(QX_train, QY_train, epochs=1, batch_size=8, shuffle=True)
        results = model.evaluate(QX_test, QY_test, batch_size=16)

    feature_dim = 2 ** 4  # dimension
    Lab = np.concatenate((y_train, y_test))
    x_train = x_train[:, 0:feature_dim]
    x_test = x_test[:, 0:feature_dim]
    weights, n = np.array([1,2,3,4,5]), 1

    encoder = qg.BinaryPhaseEncoding(ancilla=True)
    model = qg.BinaryPerceptron(weights=weights)
    measurement = qg.ProbabilityThreshold(qubits=n_qubits,
                                          p_zero=False,
                                          threshold=0.3,
                                          labels=[0, 1, 2, 3, 4],
                                          observable=qg.Observable.X())

    full_circuit = qg.combine(x_train[0], encoder, model, measurement)
    print(full_circuit)
    print('\n', model.circuit())
    pred = qg.run(x_test, encoder, model, y_test, measurement)

    return multi_confu_matrix(y_test,pred,l,m)[1]



def qnn_classify(x_train, y_train, x_test, y_test,db):
    print('\n Quantum NN')
    H_Neuron=2
    num_layers = 8                # Number of layers

    is_data_reduced = True        # Data is reduced to n classes
    reduced_classes = [1,2,3,7]   # Selected (and sorted) classes

    # Number of reduced classes
    reduced_num_classes = len(reduced_classes)
    # x_train =np.concatenate((x_train,x_train),axis=1)
    # x_test = np.concatenate((x_test, x_test), axis=1)
    n_qubits = int(H_Neuron ) # Number of hidden neurons
    # All indexes
    def quantum_network():
        train_index_f = (y_train == -1)
        tests_index_f = (y_test  == -1)

        if is_data_reduced:
          # Filter indexes
          for n_class in reduced_classes:
            train_index_f   |= (y_train == n_class)
            tests_index_f   |= (y_test == n_class)

          num_classes_q = reduced_num_classes

        # New databases
        X_ends_pre = x_train[train_index_f]
        Y_ends_pre = y_train[train_index_f]

        X_tests_pre = x_test[tests_index_f]
        Y_tests_pre = y_test[tests_index_f]


        if is_data_reduced:
          # Change categories to their new range.
          # E.g. {0,...,9} -> {0,...,4}
          for i, k in enumerate(reduced_classes):
            Y_ends_pre[Y_ends_pre == k] = i
            Y_tests_pre[Y_tests_pre == k] = i

        latent_dim = 2 ** n_qubits    # Selected latent dimensions

        class qdnncoder(tf.keras.models.Model):
          def __init__(self, latent_dim):
            super(qdnncoder, self).__init__()
            self.latent_dim = latent_dim
            self.encoder = tf.keras.Sequential([
              tf.keras.layers.Flatten(name = "faltten_1"),
              tf.keras.layers.Dense(196, activation='relu', name = "dense_1"),
              tf.keras.layers.Dense(64, activation='relu', name = "dense_2"),
              tf.keras.layers.Dense(latent_dim, activation='sigmoid', name = "dense_3"),
            ])
            self.decoder = tf.keras.Sequential([
              tf.keras.layers.Dense(64, activation='relu', name = "dense_4"),
              tf.keras.layers.Dense(196, activation='relu', name = "dense_5"),
              tf.keras.layers.Dense(784, activation='relu', name = "dense_6"),
              tf.keras.layers.Reshape((28, 28), name = "reshape_1")
            ])

          def call(self, x):
            encoded = self.encoder(x)
            decoded = self.decoder(encoded)
            return decoded

        # Prepare and compile the model
        autoencoder = qdnncoder(latent_dim)
        autoencoder.compile(optimizer='adam', loss='mae', metrics=["accuracy"])

        # Train the model with the filtered data
        autoencoder.fit(X_ends_pre, X_ends_pre, epochs=1, shuffle=True, validation_data=(X_tests_pre, X_tests_pre))

        # Encode data with our new autoencoder
        QX_train = autoencoder.encoder(X_ends_pre).numpy()
        QX_test = autoencoder.encoder(X_tests_pre).numpy()

        # Change Y values to categorical
        QY_train = tf.keras.utils.to_categorical(Y_ends_pre, num_classes_q)
        QY_test = tf.keras.utils.to_categorical(Y_tests_pre, num_classes_q)

        import pennylane as qml
        from pennylane import numpy as p_np

        from pennylane.templates.state_preparations import MottonenStatePreparation
        from pennylane.templates.layers import StronglyEntanglingLayers

        dev = qml.device("default.qubit", wires=n_qubits)


        @qml.qnode(dev, diff_method='adjoint')
        def circuit(weights, inputs=None):
            ''' Quantum QVC Circuit'''

            # Splits need to be done through the tensorflow interface
            weights_each_layer = tf.split(weights, num_or_size_splits=num_layers, axis=0)

            # Input normalization
            inputs_1 = inputs / p_np.sqrt(max(p_np.sum(inputs ** 2, axis=-1), 0.001))

            for i, W in enumerate(weights):
                # Data re-uploading technique
                if i % 2 == 0:
                    MottonenStatePreparation(inputs_1, wires=range(n_qubits))

                # Neural network layer
                StronglyEntanglingLayers(weights_each_layer[i], wires=range(n_qubits))

            # Measurement return
            return [qml.expval(qml.PauliZ(i)) for i in range(n_qubits)]

        weight_shapes = {"weights": (num_layers,n_qubits,3)}

        # Model
        input_m = tf.keras.layers.Input(shape=(2 ** n_qubits,), name = "input_0")
        keras_1 = qml.qnn.KerasLayer(circuit, weight_shapes, output_dim=n_qubits, name = "keras_1")(input_m)
        output = tf.keras.layers.Dense(num_classes_q, activation='softmax', name = "dense_1")(keras_1)

        # Model creation
        model = tf.keras.Model(inputs=input_m, outputs=output, name="mnist_quantum_model")

        # Model compilation
        model.compile(
          loss='categorical_crossentropy',
          optimizer=tf.keras.optimizers.Adam(learning_rate=0.01) ,
          metrics=[tf.keras.metrics.CategoricalAccuracy()]
        )
        model.summary()
        # Train the model
        model.fit(QX_train, QY_train, epochs=ep, batch_size=8, shuffle=True)
        results = model.evaluate(QX_test, QY_test, batch_size=16)

    feature_dim = 2 ** 4  # dimension
    Lab = np.concatenate((y_train, y_test))
    x_train = x_train[:, 0:feature_dim]
    x_test = x_test[:, 0:feature_dim]
    weights, n = np.array([1,2,3,4,5]), 1
    # Initialize random initial parameters

    encoder = qg.BinaryPhaseEncoding(ancilla=True)
    model = qg.BinaryPerceptron(weights=weights)
    measurement = qg.ProbabilityThreshold(qubits=n_qubits,
                                          p_zero=False,
                                          threshold=0.3,
                                          labels=[0, 1, 2, 3, 4],
                                          observable=qg.Observable.X())

    full_circuit = qg.combine(x_train[0], encoder, model, measurement)
    print('\n', model.circuit())
    pred = qg.run(x_test, encoder, model, y_test, measurement)
    y_pred = array(pred, axis=[0, db])
    out, cm = multi_confu_matrix(y_test, pred, l, m)
    return out, pred, cm[0], cm[1]









# def prop_qnn_classify(x_train, y_train, x_test, y_test,db):
#     print('\n Quantum NN')
#     H_Neuron=4
#     num_layers = 8                # Number of layers
#
#     is_data_reduced = True        # Data is reduced to n classes
#     reduced_classes = [1,2,3,7]   # Selected (and sorted) classes
#
#     # Number of reduced classes
#     reduced_num_classes = len(reduced_classes)
#     x_train =np.concatenate((x_train,x_train),axis=1)
#     x_test = np.concatenate((x_test, x_test), axis=1)
#     n_qubits = int(H_Neuron ) # Number of hidden neurons
#     # All indexes
#     def quantum_network():
#         train_index_f = (y_train == -1)
#         tests_index_f = (y_test  == -1)
#
#         if is_data_reduced:
#           # Filter indexes
#           for n_class in reduced_classes:
#             train_index_f   |= (y_train == n_class)
#             tests_index_f   |= (y_test == n_class)
#
#           num_classes_q = reduced_num_classes
#
#         # New databases
#         X_ends_pre = x_train[train_index_f]
#         Y_ends_pre = y_train[train_index_f]
#
#         X_tests_pre = x_test[tests_index_f]
#         Y_tests_pre = y_test[tests_index_f]
#
#
#         if is_data_reduced:
#           # Change categories to their new range.
#           # E.g. {0,...,9} -> {0,...,4}
#           for i, k in enumerate(reduced_classes):
#             Y_ends_pre[Y_ends_pre == k] = i
#             Y_tests_pre[Y_tests_pre == k] = i
#
#         latent_dim = 2 ** n_qubits    # Selected latent dimensions
#
#         class qdnncoder(tf.keras.models.Model):
#           def __init__(self, latent_dim):
#             super(qdnncoder, self).__init__()
#             self.latent_dim = latent_dim
#             self.encoder = tf.keras.Sequential([
#               tf.keras.layers.Flatten(name = "faltten_1"),
#               tf.keras.layers.Dense(196, activation='relu', name = "dense_1"),
#               tf.keras.layers.Dense(64, activation='relu', name = "dense_2"),
#               tf.keras.layers.Dense(latent_dim, activation='sigmoid', name = "dense_3"),
#             ])
#             self.decoder = tf.keras.Sequential([
#               tf.keras.layers.Dense(64, activation='relu', name = "dense_4"),
#               tf.keras.layers.Dense(196, activation='relu', name = "dense_5"),
#               tf.keras.layers.Dense(784, activation='relu', name = "dense_6"),
#               tf.keras.layers.Reshape((28, 28), name = "reshape_1")
#             ])
#
#           def call(self, x):
#             encoded = self.encoder(x)
#             decoded = self.decoder(encoded)
#             return decoded
#
#         # Prepare and compile the model
#         autoencoder = qdnncoder(latent_dim)
#         autoencoder.compile(optimizer='adam', loss='mae', metrics=["accuracy"])
#
#         # Train the model with the filtered data
#         autoencoder.fit(X_ends_pre, X_ends_pre, epochs=1, shuffle=True, validation_data=(X_tests_pre, X_tests_pre))
#
#         # Encode data with our new autoencoder
#         QX_train = autoencoder.encoder(X_ends_pre).numpy()
#         QX_test = autoencoder.encoder(X_tests_pre).numpy()
#
#         # Change Y values to categorical
#         QY_train = tf.keras.utils.to_categorical(Y_ends_pre, num_classes_q)
#         QY_test = tf.keras.utils.to_categorical(Y_tests_pre, num_classes_q)
#
#         import pennylane as qml
#         from pennylane import numpy as p_np
#
#         from pennylane.templates.state_preparations import MottonenStatePreparation
#         from pennylane.templates.layers import StronglyEntanglingLayers
#
#         dev = qml.device("default.qubit", wires=n_qubits)
#
#
#         @qml.qnode(dev, diff_method='adjoint')
#         def circuit(weights, inputs=None):
#             ''' Quantum QVC Circuit'''
#
#             # Splits need to be done through the tensorflow interface
#             weights_each_layer = tf.split(weights, num_or_size_splits=num_layers, axis=0)
#
#             # Input normalization
#             inputs_1 = inputs / p_np.sqrt(max(p_np.sum(inputs ** 2, axis=-1), 0.001))
#
#             for i, W in enumerate(weights):
#                 # Data re-uploading technique
#                 if i % 2 == 0:
#                     MottonenStatePreparation(inputs_1, wires=range(n_qubits))
#
#                 # Neural network layer
#                 StronglyEntanglingLayers(weights_each_layer[i], wires=range(n_qubits))
#
#             # Measurement return
#             return [qml.expval(qml.PauliZ(i)) for i in range(n_qubits)]
#
#         weight_shapes = {"weights": (num_layers,n_qubits,3)}
#
#         # Model
#         input_m = tf.keras.layers.Input(shape=(2 ** n_qubits,), name = "input_0")
#         keras_1 = qml.qnn.KerasLayer(circuit, weight_shapes, output_dim=n_qubits, name = "keras_1")(input_m)
#         output = tf.keras.layers.Dense(num_classes_q, activation='softmax', name = "dense_1")(keras_1)
#
#         # Model creation
#         model = tf.keras.Model(inputs=input_m, outputs=output, name="mnist_quantum_model")
#
#         # Model compilation
#         model.compile(
#           loss='categorical_crossentropy',
#           optimizer=tf.keras.optimizers.Adam(learning_rate=0.01) ,
#           metrics=[tf.keras.metrics.CategoricalAccuracy()]
#         )
#         model.summary()
#         # Train the model
#         model.fit(QX_train, QY_train, epochs=ep, batch_size=8, shuffle=True)
#         results = model.evaluate(QX_test, QY_test, batch_size=16)
#
#     feature_dim = 2 ** 4  # dimension
#     Lab = np.concatenate((y_train, y_test))
#     x_train = x_train[:, 0:feature_dim]
#     x_test = x_test[:, 0:feature_dim]
#     weights, n = np.array([1,2,3,4,5]), 1
#     # Initialize random initial parameters
#
#     class CustomBinaryPerceptronLayer(qg.BinaryPerceptron):
#         def __init__(self, activation_function='propsigmoid', **kwargs):
#             super().__init__(**kwargs)
#             self.activation_function = activation_function
#
#         def activate(self, x):
#             if self.activation_function == 'propsigmoid':
#                 if x>=1:
#                     return 0
#                 elif x<=1:
#                     return 1
#                 else:
#                     id = np.max(0,x)
#                     beta = np.min(id,6)
#                     return np.log(1+ np.exp(beta * x))/beta
#                 # return 1 / (1 + np.exp(-x))
#             elif self.activation_function == 'sigmoid':
#                 return 1 / (1 + np.exp(-x))  # Sigmoid activation function
#             elif self.activation_function == 'relu':
#                 return np.maximum(0, x)  # ReLU activation function
#             else:
#                 raise ValueError("Unknown activation function")
#
#     # Usage example
#
#     encoder = qg.BinaryPhaseEncoding(ancilla=True)
#     model = CustomBinaryPerceptronLayer(weights=weights, activation_function='relu')
#
#     # model = qg.BinaryPerceptron(weights=weights)
#     measurement = qg.ProbabilityThreshold(qubits=n_qubits,
#                                           p_zero=False,
#                                           threshold=0.3,
#                                           labels=[0, 1, 2, 3, 4],
#                                           observable=qg.Observable.X())
#
#     full_circuit = qg.combine(x_train[0], encoder, model, measurement)
#     # full_circuit.ry(x_train[i] * initial_params[i], i)
#     print(full_circuit)
#     # print('\n', model.circuit())
#     pred = qg.run(x_test, encoder, model, y_test, measurement)
#     y_pred = array(pred, axis=[1, db])
#     out, cm = multi_confu_matrix(y_test, y_pred, ll, mm)
#     return out, y_pred, cm[0], cm[1]



