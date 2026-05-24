import React, { useState, useEffect } from 'react';
import {
  View,
  Text,
  StyleSheet,
  ScrollView,
  RefreshControl,
  Alert,
  SafeAreaView,
  TouchableOpacity,
} from 'react-native';
import { Ionicons } from '@expo/vector-icons';
import { api } from '@/src/utils/api';
import { COLORS } from '@/src/constants/styles';
import type { BrandStats, StyleStats } from '@/src/types';

export default function StatsScreen() {
  const [brandStats, setBrandStats] = useState<BrandStats[]>([]);
  const [styleStats, setStyleStats] = useState<StyleStats[]>([]);
  const [loading, setLoading] = useState(false);
  const [refreshing, setRefreshing] = useState(false);
  const [activeTab, setActiveTab] = useState<'brands' | 'styles'>('brands');

  useEffect(() => {
    loadStats();
  }, []);

  const loadStats = async () => {
    try {
      setLoading(true);
      const [brands, styles] = await Promise.all([
        api.get('/stats/brands'),
        api.get('/stats/styles'),
      ]);
      setBrandStats(brands);
      setStyleStats(styles);
    } catch (error) {
      console.error('Error loading stats:', error);
      Alert.alert('Erreur', 'Impossible de charger les statistiques');
    } finally {
      setLoading(false);
    }
  };

  const onRefresh = async () => {
    setRefreshing(true);
    await loadStats();
    setRefreshing(false);
  };

  const renderStars = (rating: number) => {
    return (
      <View style={styles.starsContainer}>
        {[...Array(5)].map((_, i) => (
          <Ionicons
            key={i}
            name={i < rating / 2 ? 'star' : 'star-outline'}
            size={16}
            color="#fbbf24"
          />
        ))}
        <Text style={styles.ratingText}>{rating.toFixed(1)}</Text>
      </View>
    );
  };

  const renderBrandStats = () => (
    <View style={styles.statsContainer}>
      {brandStats.length === 0 ? (
        <View style={styles.emptyContainer}>
          <Ionicons name="bar-chart-outline" size={48} color={COLORS.textSecondary} />
          <Text style={styles.emptyText}>Pas encore de statistiques</Text>
          <Text style={styles.emptySubtext}>Ajoutez des vêtements pour voir vos stats</Text>
        </View>
      ) : (
        brandStats.map((brand, index) => (
          <View key={index} style={styles.statCard}>
            <View style={styles.statHeader}>
              <View style={styles.statRank}>
                <Text style={styles.statRankText}>#{index + 1}</Text>
              </View>
              <Text style={styles.statBrandName}>{brand.brand_name}</Text>
            </View>
            <View style={styles.statRow}>
              <View style={styles.statItem}>
                <Ionicons name="shirt" size={20} color={COLORS.primary} />
                <Text style={styles.statValue}>{brand.count}</Text>
                <Text style={styles.statLabel}>vêtements</Text>
              </View>
              <View style={styles.statDivider} />
              <View style={styles.statItem}>
                <Ionicons name="star" size={20} color="#fbbf24" />
                <Text style={styles.statValue}>{brand.average_rating.toFixed(1)}</Text>
                <Text style={styles.statLabel}>note moy.</Text>
              </View>
            </View>
          </View>
        ))
      )}
    </View>
  );

  const renderStyleStats = () => (
    <View style={styles.statsContainer}>
      {styleStats.length === 0 ? (
        <View style={styles.emptyContainer}>
          <Ionicons name="bar-chart-outline" size={48} color={COLORS.textSecondary} />
          <Text style={styles.emptyText}>Pas encore de statistiques</Text>
          <Text style={styles.emptySubtext}>Ajoutez des vêtements pour voir vos stats</Text>
        </View>
      ) : (
        styleStats.map((style, index) => (
          <View key={index} style={styles.statCard}>
            <View style={styles.statHeader}>
              <Ionicons name="color-palette" size={24} color={COLORS.secondary} />
              <Text style={styles.statStyleName}>{style.style}</Text>
            </View>
            <View style={styles.styleStatsGrid}>
              <View style={styles.styleStatItem}>
                <Text style={styles.styleStatValue}>{style.clothes_count}</Text>
                <Text style={styles.styleStatLabel}>Vêtements</Text>
              </View>
              <View style={styles.styleStatItem}>
                <Text style={styles.styleStatValue}>{style.outfits_count}</Text>
                <Text style={styles.styleStatLabel}>Tenues</Text>
              </View>
              <View style={styles.styleStatItem}>
                <Text style={styles.styleStatValue}>
                  {style.average_clothes_rating.toFixed(1)}
                </Text>
                <Text style={styles.styleStatLabel}>Note vêtements</Text>
              </View>
              <View style={styles.styleStatItem}>
                <Text style={styles.styleStatValue}>
                  {style.average_outfits_rating.toFixed(1)}
                </Text>
                <Text style={styles.styleStatLabel}>Note tenues</Text>
              </View>
            </View>
          </View>
        ))
      )}
    </View>
  );

  return (
    <SafeAreaView style={styles.container}>
      <View style={styles.header}>
        <Text style={styles.headerTitle}>Statistiques</Text>
      </View>

      <View style={styles.tabs}>
        <TouchableOpacity
          style={[styles.tab, activeTab === 'brands' && styles.activeTab]}
          onPress={() => setActiveTab('brands')}
        >
          <Text style={[styles.tabText, activeTab === 'brands' && styles.activeTabText]}>
            Marques
          </Text>
        </TouchableOpacity>
        <TouchableOpacity
          style={[styles.tab, activeTab === 'styles' && styles.activeTab]}
          onPress={() => setActiveTab('styles')}
        >
          <Text style={[styles.tabText, activeTab === 'styles' && styles.activeTabText]}>
            Styles
          </Text>
        </TouchableOpacity>
      </View>

      <ScrollView
        style={styles.scrollView}
        refreshControl={<RefreshControl refreshing={refreshing} onRefresh={onRefresh} />}
      >
        {activeTab === 'brands' ? renderBrandStats() : renderStyleStats()}
      </ScrollView>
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
  tabs: {
    flexDirection: 'row',
    backgroundColor: COLORS.card,
    borderBottomWidth: 1,
    borderBottomColor: COLORS.border,
  },
  tab: {
    flex: 1,
    paddingVertical: 16,
    alignItems: 'center',
    borderBottomWidth: 2,
    borderBottomColor: 'transparent',
  },
  activeTab: {
    borderBottomColor: COLORS.primary,
  },
  tabText: {
    fontSize: 16,
    fontWeight: '600',
    color: COLORS.textSecondary,
  },
  activeTabText: {
    color: COLORS.primary,
  },
  scrollView: {
    flex: 1,
  },
  statsContainer: {
    padding: 16,
  },
  statCard: {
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
  statHeader: {
    flexDirection: 'row',
    alignItems: 'center',
    marginBottom: 16,
  },
  statRank: {
    width: 32,
    height: 32,
    borderRadius: 16,
    backgroundColor: COLORS.primary,
    justifyContent: 'center',
    alignItems: 'center',
    marginRight: 12,
  },
  statRankText: {
    fontSize: 14,
    fontWeight: 'bold',
    color: '#ffffff',
  },
  statBrandName: {
    fontSize: 18,
    fontWeight: '600',
    color: COLORS.text,
    flex: 1,
  },
  statStyleName: {
    fontSize: 18,
    fontWeight: '600',
    color: COLORS.text,
    marginLeft: 12,
  },
  statRow: {
    flexDirection: 'row',
    justifyContent: 'space-around',
  },
  statItem: {
    alignItems: 'center',
    flex: 1,
  },
  statDivider: {
    width: 1,
    backgroundColor: COLORS.border,
    marginHorizontal: 16,
  },
  statValue: {
    fontSize: 24,
    fontWeight: 'bold',
    color: COLORS.text,
    marginTop: 4,
  },
  statLabel: {
    fontSize: 12,
    color: COLORS.textSecondary,
    marginTop: 4,
  },
  styleStatsGrid: {
    flexDirection: 'row',
    flexWrap: 'wrap',
    marginTop: 8,
  },
  styleStatItem: {
    width: '50%',
    paddingVertical: 12,
    alignItems: 'center',
  },
  styleStatValue: {
    fontSize: 28,
    fontWeight: 'bold',
    color: COLORS.primary,
  },
  styleStatLabel: {
    fontSize: 12,
    color: COLORS.textSecondary,
    marginTop: 4,
  },
  starsContainer: {
    flexDirection: 'row',
    alignItems: 'center',
  },
  ratingText: {
    marginLeft: 4,
    fontSize: 14,
    fontWeight: '600',
    color: COLORS.text,
  },
  emptyContainer: {
    alignItems: 'center',
    paddingVertical: 64,
  },
  emptyText: {
    fontSize: 18,
    fontWeight: '600',
    color: COLORS.text,
    marginTop: 16,
  },
  emptySubtext: {
    fontSize: 14,
    color: COLORS.textSecondary,
    marginTop: 8,
    textAlign: 'center',
  },
});