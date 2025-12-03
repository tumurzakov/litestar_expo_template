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
      {/* Desktop Header with Search */}
      <View style={styles.header}>
        <View style={styles.headerContent}>
          <Text style={styles.headerTitle}>Companies</Text>
          <ActionButton onPress={onCreateCompany} style={styles.createButton}>
            Create Company
          </ActionButton>
        </View>
        <View style={styles.searchWrapper}>
          <SearchInput
            testID="company-search-input"
            accessibilityLabel="Search Companies Input"
            value={searchQuery}
            onChangeText={onSearchChange}
            placeholder="Search companies..."
          />
        </View>
      </View>

      {/* Desktop Content - Sidebar + Main */}
      <View style={styles.content}>
        {/* Sidebar with filters (optional) */}
        <View style={styles.sidebar}>
          <View style={styles.sidebarSection}>
            <Text style={styles.sidebarTitle}>Filters</Text>
            {/* Filters can be added here */}
          </View>
        </View>

        {/* Main Content - Table/List View */}
        <View style={styles.main}>
          {/* Stats Bar */}
          {companies.length > 0 && (
            <View style={styles.statsBar}>
              <Text style={styles.statsText}>
                {companies.length} {companies.length === 1 ? 'company' : 'companies'}
              </Text>
            </View>
          )}

          {/* Desktop Table View */}
          {companies.length > 0 ? (
            <View style={styles.tableContainer}>
              <View style={styles.tableHeader}>
                <Text style={styles.tableHeaderText}>Company Name</Text>
                <Text style={styles.tableHeaderText}>ID</Text>
                <Text style={styles.tableHeaderText}>Actions</Text>
              </View>
              <FlatList
                data={companies}
                keyExtractor={(item) => item.id}
                renderItem={({ item }) => (
                  <View style={styles.tableRow}>
                    <Text style={styles.tableCell}>{item.name}</Text>
                    <Text style={styles.tableCell}>{item.id.slice(0, 8)}...</Text>
                    <ActionButton
                      variant="secondary"
                      onPress={() => onCompanyPress(item.id)}
                      style={styles.actionButton}
                    >
                      View
                    </ActionButton>
                  </View>
                )}
                refreshControl={
                  <RefreshControl refreshing={refreshing} onRefresh={onRefresh} tintColor="#111827" />
                }
                onEndReached={hasMore ? onLoadMore : undefined}
                onEndReachedThreshold={0.5}
                ListFooterComponent={
                  loading && companies.length > 0 ? (
                    <ActivityIndicator size="small" color="#111827" style={styles.footerLoader} />
                  ) : null
                }
              />
            </View>
          ) : (
            <View style={styles.emptyContainer}>
              <Text style={styles.emptyText}>No companies found</Text>
              <ActionButton
                testID="create-company-button-empty"
                accessibilityLabel="Create Company Button"
                onPress={onCreateCompany}
                style={styles.emptyButton}
              >
                Create Company
              </ActionButton>
            </View>
          )}
        </View>
      </View>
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
  header: {
    backgroundColor: '#FFFFFF',
    borderBottomWidth: 1,
    borderBottomColor: '#E5E7EB',
    paddingBottom: 16,
  },
  headerContent: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    padding: 24,
    paddingBottom: 16,
  },
  headerTitle: {
    fontSize: 24,
    fontWeight: '600',
    color: '#111827',
  },
  createButton: {
    minWidth: 160,
  },
  searchWrapper: {
    paddingHorizontal: 24,
  },
  content: {
    flexDirection: 'row',
    flex: 1,
  },
  sidebar: {
    width: 240,
    backgroundColor: '#FFFFFF',
    borderRightWidth: 1,
    borderRightColor: '#E5E7EB',
    paddingTop: 24,
  },
  sidebarSection: {
    paddingHorizontal: 24,
  },
  sidebarTitle: {
    fontSize: 13,
    fontWeight: '600',
    color: '#6B7280',
    textTransform: 'uppercase',
    letterSpacing: 0.5,
    marginBottom: 16,
  },
  main: {
    flex: 1,
  },
  statsBar: {
    paddingHorizontal: 24,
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
  tableContainer: {
    flex: 1,
    backgroundColor: '#FFFFFF',
    margin: 24,
    borderRadius: 10,
    borderWidth: 1,
    borderColor: '#E5E7EB',
    overflow: 'hidden',
  },
  tableHeader: {
    flexDirection: 'row',
    padding: 16,
    backgroundColor: '#F9FAFB',
    borderBottomWidth: 1,
    borderBottomColor: '#E5E7EB',
  },
  tableHeaderText: {
    flex: 1,
    fontSize: 12,
    fontWeight: '600',
    color: '#6B7280',
    textTransform: 'uppercase',
    letterSpacing: 0.5,
  },
  tableRow: {
    flexDirection: 'row',
    padding: 16,
    borderBottomWidth: 1,
    borderBottomColor: '#F3F4F6',
    alignItems: 'center',
  },
  tableCell: {
    flex: 1,
    fontSize: 15,
    color: '#111827',
    fontWeight: '400',
  },
  actionButton: {
    minWidth: 80,
    paddingVertical: 8,
    paddingHorizontal: 16,
  },
  emptyContainer: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
    padding: 48,
  },
  emptyText: {
    fontSize: 16,
    color: '#6B7280',
    marginBottom: 24,
    fontWeight: '400',
  },
  emptyButton: {
    minWidth: 180,
  },
  footerLoader: {
    marginVertical: 24,
  },
});

