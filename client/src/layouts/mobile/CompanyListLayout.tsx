import React from 'react';
import { View, Text, StyleSheet, FlatList, ActivityIndicator, RefreshControl } from 'react-native';
import { CompanyResponse } from '../../generated/api';
import { CompanyCard, SearchInput, ActionButton } from '../../components/shared';

interface CompanyListLayoutProps {
  companies: CompanyResponse[];
  loading: boolean;
  refreshing: boolean;
  error: string | null;
  searchQuery: string;
  onSearchChange: (text: string) => void;
  onRefresh: () => void;
  onLoadMore: () => void;
  onCompanyPress: (companyId: string) => void;
  onCreateCompany: () => void;
  onRetry: () => void;
  hasMore: boolean;
}

export function CompanyListLayout({
  companies,
  loading,
  refreshing,
  error,
  searchQuery,
  onSearchChange,
  onRefresh,
  onLoadMore,
  onCompanyPress,
  onCreateCompany,
  onRetry,
  hasMore,
}: CompanyListLayoutProps) {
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
        <ActionButton onPress={onRetry} testID="retry-button" accessibilityLabel="Retry Button">
          Retry
        </ActionButton>
      </View>
    );
  }

  return (
    <View style={styles.container}>
      {/* Mobile Search Bar */}
      <SearchInput
        testID="company-search-input"
        accessibilityLabel="Search Companies Input"
        value={searchQuery}
        onChangeText={onSearchChange}
        placeholder="Search companies..."
      />

      {/* Stats Bar */}
      {companies.length > 0 && (
        <View style={styles.statsBar}>
          <Text style={styles.statsText}>
            {companies.length} {companies.length === 1 ? 'company' : 'companies'}
          </Text>
        </View>
      )}

      {/* Mobile List View */}
      <FlatList
        data={companies}
        renderItem={({ item }) => (
          <CompanyCard company={item} onPress={() => onCompanyPress(item.id)} />
        )}
        keyExtractor={(item) => item.id}
        refreshControl={
          <RefreshControl
            refreshing={refreshing}
            onRefresh={onRefresh}
            tintColor="#111827"
            colors={['#111827']}
          />
        }
        onEndReached={hasMore ? onLoadMore : undefined}
        onEndReachedThreshold={0.5}
        ListEmptyComponent={
          <View style={styles.emptyContainer}>
            <Text style={styles.emptyText}>No companies found</Text>
            <ActionButton
              testID="create-company-button-empty"
              accessibilityLabel="Create Company Button"
              onPress={onCreateCompany}
              style={styles.addButton}
            >
              Create Company
            </ActionButton>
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
    width: '100%',
    minHeight: 44,
  },
  footerLoader: {
    marginVertical: 24,
  },
});

