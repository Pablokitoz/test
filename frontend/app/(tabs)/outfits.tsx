import React, { useState, useEffect } from 'react';
import {
  View,
  Text,
  StyleSheet,
  FlatList,
  TouchableOpacity,
  RefreshControl,
  Alert,
  SafeAreaView,
} from 'react-native';
import { useRouter } from 'expo-router';
import { Ionicons } from '@expo/vector-icons';
import { api } from '@/src/utils/api';
import { COLORS } from '@/src/constants/styles';
import type { Outfit } from '@/src/types';

export default function OutfitsScreen() {
  const [outfits, setOutfits] = useState<Outfit[]>([]);
  const [loading, setLoading] = useState(false);
  const [refreshing, setRefreshing] = useState(false);
  const router = useRouter();

  useEffect(() => {
    loadOutfits();
  }, []);

  const loadOutfits = async () => {
    try {
      setLoading(true);
      const data = await api.get('/outfits');
      setOutfits(data);
    } catch (error) {
      console.error('Error loading outfits:', error);
      Alert.alert('Erreur', 'Impossible de charger les tenues');
    } finally {
      setLoading(false);
    }
  };

  const onRefresh = async () => {
    setRefreshing(true);
    await loadOutfits();
    setRefreshing(false);
  };

  const renderRating = (rating: number) => {
    return (
      <View style={styles.ratingContainer}>
        {[...Array(5)].map((_, i) => (
          <Ionicons
            key={i}
            name={i < rating / 2 ? 'star' : 'star-outline'}
            size={16}
            color="#fbbf24"
          />
        ))}
        <Text style={styles.ratingText}>{rating}/10</Text>
      </View>
    );
  };

  const renderItem = ({ item }: { item: Outfit }) => (
    <View style={styles.card}>
      <View style={styles.cardHeader}>
        <View style={styles.cardHeaderLeft}>
          <Ionicons name="layers" size={24} color={COLORS.primary} />
          <Text style={styles.outfitName}>{item.name}</Text>
        </View>
        {renderRating(item.rating)}
      </View>

      <View style={styles.styleTag}>
        <Text style={styles.styleText}>{item.style}</Text>
      </View>

      <View style={styles.clothesList}>
        <Text style={styles.clothesTitle}>Vêtements ({item.clothes.length}):</Text>
        {item.clothes.map((cloth) => (
          <View key={cloth.id} style={styles.clothItem}>
            <Ionicons name="shirt-outline" size={16} color={COLORS.textSecondary} />
            <Text style={styles.clothName}>
              {cloth.name} - {cloth.brand_name}
            </Text>
          </View>
        ))}
      </View>

      <Text style={styles.date}>
        Créé le {new Date(item.created_at).toLocaleDateString('fr-FR')}
      </Text>
    </View>
  );

  const renderEmpty = () => (
    <View style={styles.emptyContainer}>
      <Ionicons name="layers-outline" size={64} color={COLORS.textSecondary} />
      <Text style={styles.emptyText}>Aucune tenue</Text>
      <Text style={styles.emptySubtext}>
        Créez votre première tenue en combinant vos vêtements
      </Text>
    </View>
  );

  return (
    <SafeAreaView style={styles.container}>
      <View style={styles.header}>
        <Text style={styles.headerTitle}>Mes Tenues</Text>
      </View>

      <FlatList
        data={outfits}
        renderItem={renderItem}
        keyExtractor={(item) => item.id}
        contentContainerStyle={styles.list}
        ListEmptyComponent={!loading ? renderEmpty : null}
        refreshControl={
          <RefreshControl refreshing={refreshing} onRefresh={onRefresh} />
        }
      />

      <TouchableOpacity
        style={styles.fab}
        onPress={() => router.push('/add-outfit' as any)}
      >
        <Ionicons name="add" size={32} color="#ffffff" />
      </TouchableOpacity>
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: COLORS.background,
  },
  header: {
    padding: 16,
    backgroundColor: COLORS.card,
    borderBottomWidth: 1,
    borderBottomColor: COLORS.border,
  },
  headerTitle: {
    fontSize: 24,
    fontWeight: 'bold',
    color: COLORS.text,
  },
  list: {
    padding: 16,
    flexGrow: 1,
  },
  card: {
    backgroundColor: COLORS.card,
    borderRadius: 12,
    padding: 16,
    marginBottom: 16,
    elevation: 2,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.1,
    shadowRadius: 4,
  },
  cardHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: 12,
  },
  cardHeaderLeft: {
    flexDirection: 'row',
    alignItems: 'center',
    flex: 1,
  },
  outfitName: {
    fontSize: 18,
    fontWeight: '600',
    color: COLORS.text,
    marginLeft: 12,
    flex: 1,
  },
  ratingContainer: {
    flexDirection: 'row',
    alignItems: 'center',
  },
  ratingText: {
    marginLeft: 4,
    fontSize: 12,
    color: COLORS.text,
    fontWeight: '600',
  },
  styleTag: {
    alignSelf: 'flex-start',
    backgroundColor: COLORS.primary + '20',
    paddingHorizontal: 12,
    paddingVertical: 6,
    borderRadius: 8,
    marginBottom: 12,
  },
  styleText: {
    fontSize: 14,
    color: COLORS.primary,
    fontWeight: '600',
  },
  clothesList: {
    marginTop: 8,
  },
  clothesTitle: {
    fontSize: 14,
    fontWeight: '600',
    color: COLORS.text,
    marginBottom: 8,
  },
  clothItem: {
    flexDirection: 'row',
    alignItems: 'center',
    paddingVertical: 4,
  },
  clothName: {
    fontSize: 14,
    color: COLORS.textSecondary,
    marginLeft: 8,
  },
  date: {
    fontSize: 12,
    color: COLORS.textSecondary,
    marginTop: 12,
  },
  emptyContainer: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
    paddingVertical: 64,
  },
  emptyText: {
    fontSize: 20,
    fontWeight: '600',
    color: COLORS.text,
    marginTop: 16,
  },
  emptySubtext: {
    fontSize: 14,
    color: COLORS.textSecondary,
    marginTop: 8,
    textAlign: 'center',
    paddingHorizontal: 32,
  },
  fab: {
    position: 'absolute',
    right: 16,
    bottom: 16,
    width: 64,
    height: 64,
    borderRadius: 32,
    backgroundColor: COLORS.primary,
    justifyContent: 'center',
    alignItems: 'center',
    elevation: 4,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 4 },
    shadowOpacity: 0.3,
    shadowRadius: 8,
  },
});