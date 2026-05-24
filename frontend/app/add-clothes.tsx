import React, { useState, useEffect } from 'react';
import {
  View,
  Text,
  TextInput,
  StyleSheet,
  TouchableOpacity,
  ScrollView,
  Image,
  Alert,
  KeyboardAvoidingView,
  Platform,
  SafeAreaView,
} from 'react-native';
import { useRouter } from 'expo-router';
import * as ImagePicker from 'expo-image-picker';
import { Ionicons } from '@expo/vector-icons';
import { api } from '@/src/utils/api';
import { COLORS, STYLES } from '@/src/constants/styles';
import type { Brand } from '@/src/types';

export default function AddClothesScreen() {
  const [name, setName] = useState('');
  const [selectedBrand, setSelectedBrand] = useState<Brand | null>(null);
  const [selectedStyle, setSelectedStyle] = useState<string>(STYLES[0]);
  const [rating, setRating] = useState(5);
  const [photo, setPhoto] = useState<string | null>(null);
  const [brands, setBrands] = useState<Brand[]>([]);
  const [showBrandModal, setShowBrandModal] = useState(false);
  const [showStyleModal, setShowStyleModal] = useState(false);
  const [newBrandName, setNewBrandName] = useState('');
  const [loading, setLoading] = useState(false);
  const router = useRouter();

  useEffect(() => {
    loadBrands();
    requestPermissions();
  }, []);

  const requestPermissions = async () => {
    const { status } = await ImagePicker.requestMediaLibraryPermissionsAsync();
    if (status !== 'granted') {
      Alert.alert('Permission requise', 'Nous avons besoin d\'accéder à vos photos');
    }
  };

  const loadBrands = async () => {
    try {
      const data = await api.get('/brands');
      setBrands(data);
    } catch (error) {
      console.error('Error loading brands:', error);
    }
  };

  const pickImage = async () => {
    try {
      const result = await ImagePicker.launchImagePickerAsync({
        mediaTypes: 'images',
        allowsEditing: true,
        aspect: [4, 3],
        quality: 0.7,
        base64: true,
      });

      if (!result.canceled && result.assets[0].base64) {
        setPhoto(`data:image/jpeg;base64,${result.assets[0].base64}`);
      }
    } catch (error) {
      console.error('Error picking image:', error);
      Alert.alert('Erreur', 'Impossible de sélectionner l\'image');
    }
  };

  const takePhoto = async () => {
    try {
      const { status } = await ImagePicker.requestCameraPermissionsAsync();
      if (status !== 'granted') {
        Alert.alert('Permission requise', 'Nous avons besoin d\'accéder à la caméra');
        return;
      }

      const result = await ImagePicker.launchCameraAsync({
        allowsEditing: true,
        aspect: [4, 3],
        quality: 0.7,
        base64: true,
      });

      if (!result.canceled && result.assets[0].base64) {
        setPhoto(`data:image/jpeg;base64,${result.assets[0].base64}`);
      }
    } catch (error) {
      console.error('Error taking photo:', error);
      Alert.alert('Erreur', 'Impossible de prendre une photo');
    }
  };

  const showImageOptions = () => {
    Alert.alert(
      'Ajouter une photo',
      'Choisissez une option',
      [
        { text: 'Prendre une photo', onPress: takePhoto },
        { text: 'Galerie', onPress: pickImage },
        { text: 'Annuler', style: 'cancel' },
      ]
    );
  };

  const addNewBrand = async () => {
    if (!newBrandName.trim()) {
      Alert.alert('Erreur', 'Veuillez entrer un nom de marque');
      return;
    }

    try {
      const newBrand = await api.post('/brands', { name: newBrandName.trim() });
      setBrands([...brands, newBrand]);
      setSelectedBrand(newBrand);
      setNewBrandName('');
      setShowBrandModal(false);
      Alert.alert('Succès', 'Marque ajoutée avec succès');
    } catch (error: any) {
      Alert.alert('Erreur', error.response?.data?.detail || 'Impossible d\'ajouter la marque');
    }
  };

  const handleSubmit = async () => {
    if (!name.trim()) {
      Alert.alert('Erreur', 'Veuillez entrer un nom');
      return;
    }
    if (!selectedBrand) {
      Alert.alert('Erreur', 'Veuillez sélectionner une marque');
      return;
    }
    if (!photo) {
      Alert.alert('Erreur', 'Veuillez ajouter une photo');
      return;
    }

    setLoading(true);
    try {
      await api.post('/clothes', {
        name: name.trim(),
        brand_id: selectedBrand.id,
        style: selectedStyle,
        rating: rating,
        photo_base64: photo,
      });
      Alert.alert('Succès', 'Vêtement ajouté avec succès');
      router.back();
    } catch (error: any) {
      Alert.alert('Erreur', error.response?.data?.detail || 'Impossible d\'ajouter le vêtement');
    } finally {
      setLoading(false);
    }
  };

  const renderRatingStars = () => (
    <View style={styles.ratingContainer}>
      <Text style={styles.label}>Note: {rating}/10</Text>
      <View style={styles.ratingStars}>
        {[1, 2, 3, 4, 5, 6, 7, 8, 9, 10].map((value) => (
          <TouchableOpacity key={value} onPress={() => setRating(value)}>
            <Ionicons
              name={value <= rating ? 'star' : 'star-outline'}
              size={28}
              color="#fbbf24"
              style={styles.star}
            />
          </TouchableOpacity>
        ))}
      </View>
    </View>
  );

  return (
    <SafeAreaView style={styles.container}>
      <View style={styles.header}>
        <TouchableOpacity onPress={() => router.back()} style={styles.backButton}>
          <Ionicons name="arrow-back" size={24} color={COLORS.text} />
        </TouchableOpacity>
        <Text style={styles.headerTitle}>Ajouter un vêtement</Text>
        <View style={{ width: 40 }} />
      </View>

      <KeyboardAvoidingView
        style={{ flex: 1 }}
        behavior={Platform.OS === 'ios' ? 'padding' : 'height'}
      >
        <ScrollView style={styles.content} keyboardShouldPersistTaps="handled">
          {/* Photo */}
          <TouchableOpacity style={styles.photoContainer} onPress={showImageOptions}>
            {photo ? (
              <Image source={{ uri: photo }} style={styles.photo} resizeMode="cover" />
            ) : (
              <View style={styles.photoPlaceholder}>
                <Ionicons name="camera" size={48} color={COLORS.textSecondary} />
                <Text style={styles.photoPlaceholderText}>Ajouter une photo</Text>
              </View>
            )}
          </TouchableOpacity>

          {/* Name */}
          <View style={styles.field}>
            <Text style={styles.label}>Nom du vêtement *</Text>
            <TextInput
              style={styles.input}
              placeholder="Ex: T-shirt noir"
              value={name}
              onChangeText={setName}
            />
          </View>

          {/* Brand */}
          <View style={styles.field}>
            <Text style={styles.label}>Marque *</Text>
            <TouchableOpacity
              style={styles.selector}
              onPress={() => setShowBrandModal(!showBrandModal)}
            >
              <Text style={[styles.selectorText, !selectedBrand && styles.placeholder]}>
                {selectedBrand ? selectedBrand.name : 'Sélectionner une marque'}
              </Text>
              <Ionicons name="chevron-down" size={20} color={COLORS.textSecondary} />
            </TouchableOpacity>

            {showBrandModal && (
              <View style={styles.modal}>
                <ScrollView style={styles.modalScroll}>
                  {brands.map((brand) => (
                    <TouchableOpacity
                      key={brand.id}
                      style={styles.modalItem}
                      onPress={() => {
                        setSelectedBrand(brand);
                        setShowBrandModal(false);
                      }}
                    >
                      <Text style={styles.modalItemText}>{brand.name}</Text>
                      {selectedBrand?.id === brand.id && (
                        <Ionicons name="checkmark" size={20} color={COLORS.primary} />
                      )}
                    </TouchableOpacity>
                  ))}
                </ScrollView>

                <View style={styles.addBrandContainer}>
                  <TextInput
                    style={styles.addBrandInput}
                    placeholder="Nouvelle marque"
                    value={newBrandName}
                    onChangeText={setNewBrandName}
                  />
                  <TouchableOpacity style={styles.addBrandButton} onPress={addNewBrand}>
                    <Ionicons name="add" size={24} color="#ffffff" />
                  </TouchableOpacity>
                </View>
              </View>
            )}
          </View>

          {/* Style */}
          <View style={styles.field}>
            <Text style={styles.label}>Style *</Text>
            <TouchableOpacity
              style={styles.selector}
              onPress={() => setShowStyleModal(!showStyleModal)}
            >
              <Text style={styles.selectorText}>{selectedStyle}</Text>
              <Ionicons name="chevron-down" size={20} color={COLORS.textSecondary} />
            </TouchableOpacity>

            {showStyleModal && (
              <View style={styles.modal}>
                {STYLES.map((style) => (
                  <TouchableOpacity
                    key={style}
                    style={styles.modalItem}
                    onPress={() => {
                      setSelectedStyle(style);
                      setShowStyleModal(false);
                    }}
                  >
                    <Text style={styles.modalItemText}>{style}</Text>
                    {selectedStyle === style && (
                      <Ionicons name="checkmark" size={20} color={COLORS.primary} />
                    )}
                  </TouchableOpacity>
                ))}
              </View>
            )}
          </View>

          {/* Rating */}
          <View style={styles.field}>
            {renderRatingStars()}
          </View>

          <TouchableOpacity
            style={[styles.submitButton, loading && styles.buttonDisabled]}
            onPress={handleSubmit}
            disabled={loading}
          >
            <Text style={styles.submitButtonText}>
              {loading ? 'Ajout en cours...' : 'Ajouter'}
            </Text>
          </TouchableOpacity>
        </ScrollView>
      </KeyboardAvoidingView>
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: COLORS.background,
  },
  header: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'space-between',
    padding: 16,
    backgroundColor: COLORS.card,
    borderBottomWidth: 1,
    borderBottomColor: COLORS.border,
  },
  backButton: {
    width: 40,
    height: 40,
    justifyContent: 'center',
  },
  headerTitle: {
    fontSize: 18,
    fontWeight: '600',
    color: COLORS.text,
  },
  content: {
    flex: 1,
    padding: 16,
  },
  photoContainer: {
    width: '100%',
    height: 250,
    borderRadius: 12,
    overflow: 'hidden',
    marginBottom: 24,
  },
  photo: {
    width: '100%',
    height: '100%',
  },
  photoPlaceholder: {
    width: '100%',
    height: '100%',
    backgroundColor: COLORS.inputBackground,
    justifyContent: 'center',
    alignItems: 'center',
    borderWidth: 2,
    borderColor: COLORS.border,
    borderStyle: 'dashed',
  },
  photoPlaceholderText: {
    marginTop: 8,
    fontSize: 16,
    color: COLORS.textSecondary,
  },
  field: {
    marginBottom: 20,
  },
  label: {
    fontSize: 16,
    fontWeight: '600',
    color: COLORS.text,
    marginBottom: 8,
  },
  input: {
    backgroundColor: COLORS.card,
    borderRadius: 12,
    padding: 16,
    fontSize: 16,
    color: COLORS.text,
    borderWidth: 1,
    borderColor: COLORS.border,
  },
  selector: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    backgroundColor: COLORS.card,
    borderRadius: 12,
    padding: 16,
    borderWidth: 1,
    borderColor: COLORS.border,
  },
  selectorText: {
    fontSize: 16,
    color: COLORS.text,
  },
  placeholder: {
    color: COLORS.textSecondary,
  },
  modal: {
    marginTop: 8,
    backgroundColor: COLORS.card,
    borderRadius: 12,
    borderWidth: 1,
    borderColor: COLORS.border,
    maxHeight: 300,
  },
  modalScroll: {
    maxHeight: 200,
  },
  modalItem: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    padding: 16,
    borderBottomWidth: 1,
    borderBottomColor: COLORS.border,
  },
  modalItemText: {
    fontSize: 16,
    color: COLORS.text,
  },
  addBrandContainer: {
    flexDirection: 'row',
    padding: 8,
    borderTopWidth: 1,
    borderTopColor: COLORS.border,
  },
  addBrandInput: {
    flex: 1,
    backgroundColor: COLORS.inputBackground,
    borderRadius: 8,
    padding: 12,
    marginRight: 8,
    fontSize: 14,
  },
  addBrandButton: {
    width: 44,
    height: 44,
    borderRadius: 8,
    backgroundColor: COLORS.primary,
    justifyContent: 'center',
    alignItems: 'center',
  },
  ratingContainer: {
    marginBottom: 8,
  },
  ratingStars: {
    flexDirection: 'row',
    flexWrap: 'wrap',
    marginTop: 8,
  },
  star: {
    marginRight: 4,
    marginBottom: 4,
  },
  submitButton: {
    backgroundColor: COLORS.primary,
    height: 56,
    borderRadius: 12,
    justifyContent: 'center',
    alignItems: 'center',
    marginTop: 8,
    marginBottom: 32,
  },
  buttonDisabled: {
    opacity: 0.6,
  },
  submitButtonText: {
    color: '#ffffff',
    fontSize: 18,
    fontWeight: '600',
  },
});
