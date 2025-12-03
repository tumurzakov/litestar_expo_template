import React from 'react';
import { View, Text, StyleSheet } from 'react-native';
import { StatCard, ActionButton } from '../../components/shared';

interface DashboardLayoutProps {
  stats: Array<{ label: string; value: string; change: string }>;
  onCreateCompany: () => void;
  onViewCompanies: () => void;
}

export function DashboardLayout({
  stats,
  onCreateCompany,
  onViewCompanies,
}: DashboardLayoutProps) {
  return (
    <View style={styles.container}>
      {/* Desktop Header */}
      <View style={styles.header}>
        <Text style={styles.headerTitle}>TimCRM</Text>
        <Text style={styles.headerSubtitle}>Customer Relationship Management</Text>
      </View>

      {/* Desktop Content - Sidebar + Main */}
      <View style={styles.content}>
        {/* Sidebar Navigation */}
        <View style={styles.sidebar}>
          <View style={styles.navItem}>
            <Text style={styles.navText}>Dashboard</Text>
          </View>
          <View style={styles.navItem}>
            <Text style={styles.navText}>Companies</Text>
          </View>
        </View>

        {/* Main Content Area */}
        <View style={styles.main}>
          {/* Stats Grid - 3 columns for desktop */}
          <View style={styles.statsGrid}>
            {stats.map((stat, index) => (
              <StatCard key={index} {...stat} />
            ))}
          </View>

          {/* Quick Actions - Horizontal for desktop */}
          <View style={styles.section}>
            <Text style={styles.sectionTitle}>Quick Actions</Text>
            <View style={styles.actionsRow}>
              <ActionButton
                testID="dashboard-create-company-button"
                accessibilityLabel="Create Company Button"
                onPress={onCreateCompany}
                style={styles.actionButton}
              >
                Create Company
              </ActionButton>
              <ActionButton
                testID="dashboard-view-companies-button"
                accessibilityLabel="View All Companies Button"
                variant="secondary"
                onPress={onViewCompanies}
                style={styles.actionButton}
              >
                View All Companies
              </ActionButton>
            </View>
          </View>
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
  header: {
    padding: 24,
    paddingTop: 32,
    backgroundColor: '#FFFFFF',
    borderBottomWidth: 1,
    borderBottomColor: '#E5E7EB',
  },
  headerTitle: {
    fontSize: 32,
    fontWeight: '600',
    color: '#111827',
    marginBottom: 4,
    letterSpacing: -0.5,
  },
  headerSubtitle: {
    fontSize: 15,
    color: '#6B7280',
    fontWeight: '400',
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
  navItem: {
    paddingVertical: 12,
    paddingHorizontal: 24,
    borderBottomWidth: 1,
    borderBottomColor: '#F3F4F6',
  },
  navText: {
    fontSize: 15,
    fontWeight: '500',
    color: '#111827',
  },
  main: {
    flex: 1,
    padding: 24,
  },
  statsGrid: {
    flexDirection: 'row',
    gap: 16,
    marginBottom: 32,
  },
  section: {
    marginTop: 8,
  },
  sectionTitle: {
    fontSize: 18,
    fontWeight: '600',
    color: '#111827',
    marginBottom: 16,
  },
  actionsRow: {
    flexDirection: 'row',
    gap: 12,
  },
  actionButton: {
    minWidth: 180,
  },
});

