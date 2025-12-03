import React, { useEffect, useState, useCallback } from 'react';
import {
  View,
  Text,
  StyleSheet,
  FlatList,
  TouchableOpacity,
  ActivityIndicator,
  RefreshControl,
  TextInput,
} from 'react-native';
import { useFocusEffect } from '@react-navigation/native';
import { CompanyResponse } from '../generated/api';
import { apiService, PaginatedCompanies } from '../services/apiService';

interface CompanyListScreenProps {
  navigation: any;
}

export default function CompanyListScreen({ navigation }: CompanyListScreenProps) {
  const [companies, setCompanies] = useState<CompanyResponse[]>([]);
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);
  const [page, setPage] = useState(1);
  const [totalPages, setTotalPages] = useState(1);
  const [error, setError] = useState<string | null>(null);
  const [searchQuery, setSearchQuery] = useState('');

  const loadCompanies = async (pageNum: number = 1) => {
    try {
      setError(null);
      const data: PaginatedCompanies = await apiService.getCompanies(pageNum, 20);
      if (pageNum === 1) {
        setCompanies(data.companies);
      } else {
        setCompanies((prev) => [...prev, ...data.companies]);
      }
      setPage(data.page);
      setTotalPages(data.totalPages);
    } catch (err: any) {
      setError(err.message || 'Failed to load companies');
      console.error('Error loading companies:', err);
    } finally {
      setLoading(false);
      setRefreshing(false);
    }
  };

  useEffect(() => {
    loadCompanies();
  }, []);

  useFocusEffect(
    useCallback(() => {
      loadCompanies(1);
    }, [])
  );

  const handleRefresh = () => {
    setRefreshing(true);
    loadCompanies(1);
  };

  const handleLoadMore = () => {
    if (page < totalPages && !loading) {
      loadCompanies(page + 1);
    }
  };

  const filteredCompanies = companies.filter((company) =>
    company.name.toLowerCase().includes(searchQuery.toLowerCase())
  );

  const renderCompany = ({ item }: { item: CompanyResponse }) => (
    <TouchableOpacity
      testID={`company-item-${item.id}`}
      accessibilityLabel={`Company ${item.name}`}
      accessibilityRole="button"
      style={styles.companyCard}
      onPress={() => navigation.navigate('CompanyDetail', { companyId: item.id })}
      activeOpacity={0.7}
    >
      <View style={styles.cardContent}>
        <View style={styles.companyInfo}>
          <Text testID={`company-name-${item.id}`} style={styles.companyName}>{item.name}</Text>
          <Text style={styles.companyId}>{item.id.slice(0, 8)}...</Text>
        </View>
        <Text style={styles.chevron}>›</Text>
      </View>
    </TouchableOpacity>
  );

  if (loading && companies.length === 0) {
    return (
      <View style={styles.centerContainer}>
        <ActivityIndicator size="large" color="#111827" />
        <Text style={styles.loadingText}>Loading companies...</Text>
      </View>
    );
  }

  if (error && companies.length === 0) {
    return (
      <View style={styles.centerContainer}>
        <Text style={styles.errorText}>{error}</Text>
        <TouchableOpacity
          testID="retry-button"
          accessibilityLabel="Retry Button"
          accessibilityRole="button"
          style={styles.retryButton}
          onPress={() => loadCompanies(1)}
        >
          <Text style={styles.retryButtonText}>Retry</Text>
        </TouchableOpacity>
      </View>
    );
  }

  return (
    <View style={styles.container}>
      {/* Search Bar */}
      <View style={styles.searchContainer}>
        <TextInput
          testID="company-search-input"
          accessibilityLabel="Search Companies Input"
          style={styles.searchInput}
          placeholder="Search companies..."
          placeholderTextColor="#9CA3AF"
          value={searchQuery}
          onChangeText={setSearchQuery}
        />
      </View>

      {/* Stats */}
      {filteredCompanies.length > 0 && (
        <View style={styles.statsBar}>
          <Text style={styles.statsText}>
            {filteredCompanies.length} {filteredCompanies.length === 1 ? 'company' : 'companies'}
          </Text>
        </View>
      )}

      <FlatList
        data={filteredCompanies}
        renderItem={renderCompany}
        keyExtractor={(item) => item.id}
        refreshControl={
          <RefreshControl
            refreshing={refreshing}
            onRefresh={handleRefresh}
            tintColor="#111827"
            colors={['#111827']}
          />
        }
        onEndReached={handleLoadMore}
        onEndReachedThreshold={0.5}
        ListEmptyComponent={
          <View style={styles.emptyContainer}>
            <Text style={styles.emptyText}>No companies found</Text>
            <TouchableOpacity
              testID="create-company-button-empty"
              accessibilityLabel="Create Company Button"
              accessibilityRole="button"
              style={styles.addButton}
              onPress={() => navigation.navigate('CompanyForm')}
            >
              <Text style={styles.addButtonText}>Create Company</Text>
            </TouchableOpacity>
          </View>
        }
        ListFooterComponent={
          loading && companies.length > 0 ? (
            <ActivityIndicator size="small" color="#111827" style={styles.footerLoader} />
          ) : null
        }
        contentContainerStyle={styles.listContent}
        showsVerticalScrollIndicator={false}
      />
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#FAFAFA',
  },
  centerContainer: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
    backgroundColor: '#FAFAFA',
  },
  loadingText: {
    marginTop: 16,
    color: '#6B7280',
    fontSize: 15,
    fontWeight: '400',
  },
  errorText: {
    color: '#DC2626',
    fontSize: 15,
    marginBottom: 24,
    textAlign: 'center',
    fontWeight: '400',
  },
  retryButton: {
    backgroundColor: '#111827',
    paddingHorizontal: 24,
    paddingVertical: 12,
    borderRadius: 8,
  },
  retryButtonText: {
    color: '#FFFFFF',
    fontSize: 15,
    fontWeight: '500',
  },
  searchContainer: {
    padding: 16,
    backgroundColor: '#FFFFFF',
    borderBottomWidth: 1,
    borderBottomColor: '#E5E7EB',
  },
  searchInput: {
    backgroundColor: '#F9FAFB',
    borderRadius: 10,
    paddingHorizontal: 16,
    paddingVertical: 12,
    fontSize: 15,
    color: '#111827',
    borderWidth: 1,
    borderColor: '#E5E7EB',
  },
  statsBar: {
    paddingHorizontal: 16,
    paddingVertical: 12,
    backgroundColor: '#FFFFFF',
    borderBottomWidth: 1,
    borderBottomColor: '#E5E7EB',
  },
  statsText: {
    fontSize: 13,
    color: '#6B7280',
    fontWeight: '400',
  },
  listContent: {
    padding: 16,
  },
  companyCard: {
    backgroundColor: '#FFFFFF',
    borderRadius: 10,
    marginBottom: 8,
    borderWidth: 1,
    borderColor: '#E5E7EB',
  },
  cardContent: {
    flexDirection: 'row',
    alignItems: 'center',
    padding: 16,
  },
  companyInfo: {
    flex: 1,
  },
  companyName: {
    fontSize: 16,
    fontWeight: '500',
    color: '#111827',
    marginBottom: 4,
  },
  companyId: {
    fontSize: 13,
    color: '#9CA3AF',
    fontWeight: '400',
  },
  chevron: {
    fontSize: 20,
    color: '#D1D5DB',
    fontWeight: '300',
  },
  emptyContainer: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
    padding: 48,
    minHeight: 400,
  },
  emptyText: {
    fontSize: 16,
    color: '#6B7280',
    marginBottom: 24,
    fontWeight: '400',
  },
  addButton: {
    backgroundColor: '#111827',
    paddingHorizontal: 24,
    paddingVertical: 12,
    borderRadius: 8,
    // Ensure button is visible for Playwright
    minHeight: 44,
    justifyContent: 'center',
    alignItems: 'center',
  },
  addButtonText: {
    color: '#FFFFFF',
    fontSize: 15,
    fontWeight: '500',
    textAlign: 'center',
  },
  footerLoader: {
    marginVertical: 24,
  },
});
