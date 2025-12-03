import React from 'react';
import { useDeviceType } from '../hooks/useDeviceType';
import { DashboardWebLayout, DashboardMobileLayout } from '../layouts';

interface DashboardScreenProps {
  navigation: any;
}

export default function DashboardScreen({ navigation }: DashboardScreenProps) {
  const deviceType = useDeviceType();
  const Layout = deviceType === 'web' ? DashboardWebLayout : DashboardMobileLayout;

  const stats = [
    { label: 'Total Companies', value: '0', change: '+0' },
    { label: 'Active', value: '0', change: '+0' },
    { label: 'This Month', value: '0', change: '+0' },
  ];

  return (
    <Layout
      stats={stats}
      onCreateCompany={() => navigation.navigate('CompanyForm')}
      onViewCompanies={() => navigation.navigate('CompanyList')}
    />
  );
}
