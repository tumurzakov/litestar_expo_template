import React, { useEffect, useState, useCallback } from 'react';
import { useFocusEffect } from '@react-navigation/native';
import { useDeviceType } from '../hooks/useDeviceType';
import { CompanyListWebLayout, CompanyListMobileLayout } from '../layouts';
import { apiService, PaginatedCompanies } from '../services/apiService';
import { CompanyResponse } from '../generated/api';

interface CompanyListScreenProps {
  navigation: any;
}

export default function CompanyListScreen({ navigation }: CompanyListScreenProps) {
  const deviceType = useDeviceType();
  const Layout = deviceType === 'web' ? CompanyListWebLayout : CompanyListMobileLayout;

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

  return (
    <Layout
      companies={filteredCompanies}
      loading={loading}
      refreshing={refreshing}
      error={error}
      searchQuery={searchQuery}
      onSearchChange={setSearchQuery}
      onRefresh={handleRefresh}
      onLoadMore={handleLoadMore}
      onCompanyPress={(companyId) => navigation.navigate('CompanyDetail', { companyId })}
      onCreateCompany={() => navigation.navigate('CompanyForm')}
      onRetry={() => loadCompanies(1)}
      hasMore={page < totalPages}
    />
  );
}
