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
  FlatList,
} from 'react-native';
import { useRouter } from 'expo-router';
import { Ionicons } from '@expo/vector-icons';
import { api } from '@/src/utils/api';
import { COLORS, STYLES } from '@/src/constants/styles';
import type { Clothes } from '@/src/types';

export default function AddOutfitScreen() {
  const [name, setName] = useState('');
  const [selectedStyle, setSelectedStyle] = useState<string>(STYLES[0]);
  const [rating, setRating] = useState(5);
  const [allClothes, setAllClothes] = useState<Clothes[]>([]);
  const [selectedClothesIds, setSelectedClothesIds] = useState<string[]>([]);
  const [showStyleModal, setShowStyleModal] = useState(false);
  const [loading, setLoading] = useState(false);
  const router = useRouter();

  useEffect(() => {
    loadClothes();
  }, []);

  const loadClothes = async () => {
    try {
      const data = await api.get('/clothes');
      setAllClothes(data);
    } catch (error) {
      console.error('Error loading clothes:', error);
    }
  };

  const toggleCloth = (clothId: string) => {
    if (selectedClothesIds.includes(clothId)) {
      setSelectedClothesIds(selectedClothesIds.filter((id) => id !== clothId));
    } else {
      setSelectedClothesIds([...selectedClothesIds, clothId]);
    }
  };

  const handleSubmit = async () => {
    if (!name.trim()) {
      Alert.alert('Erreur', 'Veuillez entrer un nom pour la tenue');
      return;
    }
    if (selectedClothesIds.length === 0) {
      Alert.alert('Erreur', 'Veuillez sélectionner au moins un vêtement');
      return;
    }

    setLoading(true);
    try {
      await api.post('/outfits', {
        name: name.trim(),
        clothes_ids: selectedClothesIds,
        rating: rating,
        style: selectedStyle,
      });
      Alert.alert('Succès', 'Tenue créée avec succès');
      router.back();
    } catch (error: any) {
      Alert.alert('Erreur', error.response?.data?.detail || 'Impossible de créer la tenue');
    } finally {
      setLoading(false);
    }
  };

  const renderClothItem = ({ item }: { item: Clothes }) => {
    const isSelected = selectedClothesIds.includes(item.id);
    return (
      <TouchableOpacity
        style={[styles.clothCard, isSelected && styles.clothCardSelected]}
        onPress={() => toggleCloth(item.id)}
      >
        <Image source={{ uri: item.photo_base64 }} style={styles.clothImage} />
        {isSelected && (
          <View style={styles.checkmark}>
            <Ionicons name="checkmark-circle" size={32} color={COLORS.primary} />
          </View>
        )}
        <View style={styles.clothInfo}>
          <Text style={styles.clothName} numberOfLines={1}>{item.name}</Text>
          <Text style={styles.clothBrand} numberOfLines={1}>{item.brand_name}</Text>
        </View>
      </TouchableOpacity>
    );
  };

  return (
    <SafeAreaView style={styles.container}>
      <View style={styles.header}>
        <TouchableOpacity onPress={() => router.back()} style={styles.backButton}>
          <Ionicons name="arrow-back" size={24} color={COLORS.text} />
        </TouchableOpacity>
        <Text style={styles.headerTitle}>Nouvelle tenue</Text>
        <View style={{ width: 40 }} />
      </View>

      <KeyboardAvoidingView
        style={{ flex: 1 }}
        behavior={Platform.OS === 'ios' ? 'padding' : 'height'}
      >
        <ScrollView style={styles.content} keyboardShouldPersistTaps="handled">
          {/* Name */}
          <View style={styles.field}>
            <Text style={styles.label}>Nom de la tenue *</Text>
            <TextInput
              style={styles.input}
              placeholder="Ex: Tenue de soirée"
              value={name}
              onChangeText={setName}
            />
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

          {/* Clothes Selection */}
          <View style={styles.field}>
            <Text style={styles.label}>
              Vêtements ({selectedClothesIds.length} sélectionné(s)) *
            </Text>
            {allClothes.length === 0 ? (
              <View style={styles.emptyClothes}>
                <Ionicons name="shirt-outline" size={48} color={COLORS.textSecondary} />
                <Text style={styles.emptyClothesText}>
                  Aucun vêtement disponible. Ajoutez-en d&apos;abord!
                </Text>
              </View>
            ) : (
              <FlatList
                data={allClothes}
                renderItem={renderClothItem}
                keyExtractor={(item) => item.id}
                numColumns={2}
                scrollEnabled={false}
                contentContainerStyle={styles.clothesList}
              />
            )}
          </View>

          <TouchableOpacity
            style={[styles.submitButton, loading && styles.buttonDisabled]}
            onPress={handleSubmit}
            disabled={loading}
          >
            <Text style={styles.submitButtonText}>
              {loading ? 'Création...' : 'Créer la tenue'}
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
  modal: {
    marginTop: 8,
    backgroundColor: COLORS.card,
    borderRadius: 12,
    borderWidth: 1,
    borderColor: COLORS.border,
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
  ratingStars: {
    flexDirection: 'row',
    flexWrap: 'wrap',
    marginTop: 8,
  },
  star: {
    marginRight: 4,
    marginBottom: 4,
  },
  clothesList: {
    paddingTop: 8,
  },
  clothCard: {
    flex: 1,
    margin: 4,
    backgroundColor: COLORS.card,
    borderRadius: 12,
    overflow: 'hidden',
    borderWidth: 2,
    borderColor: 'transparent',
  },
  clothCardSelected: {
    borderColor: COLORS.primary,
  },
  clothImage: {
    width: '100%',
    height: 120,
    backgroundColor: COLORS.inputBackground,
  },
  checkmark: {
    position: 'absolute',
    top: 8,
    right: 8,
    backgroundColor: '#ffffff',
    borderRadius: 16,
  },
  clothInfo: {
    padding: 8,
  },
  clothName: {
    fontSize: 14,
    fontWeight: '600',
    color: COLORS.text,
  },
  clothBrand: {
    fontSize: 12,
    color: COLORS.textSecondary,
    marginTop: 2,
  },
  emptyClothes: {
    alignItems: 'center',
    padding: 32,
    backgroundColor: COLORS.card,
    borderRadius: 12,
  },
  emptyClothesText: {
    fontSize: 14,
    color: COLORS.textSecondary,
    marginTop: 8,
    textAlign: 'center',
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
