import React from 'react';
import { View, Text, StyleSheet, ScrollView } from 'react-native';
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
    <ScrollView style={styles.container} showsVerticalScrollIndicator={false}>
      {/* Mobile Header */}
      <View style={styles.header}>
        <Text style={styles.headerTitle}>TimCRM</Text>
        <Text style={styles.headerSubtitle}>Customer Relationship Management</Text>
      </View>

      {/* Stats Container - Flexible for mobile */}
      <View style={styles.statsContainer}>
        {stats.map((stat, index) => (
          <StatCard key={index} {...stat} />
        ))}
      </View>

      {/* Quick Actions - Vertical for mobile */}
      <View style={styles.section}>
        <Text style={styles.sectionTitle}>Quick Actions</Text>
        <View style={styles.actionsContainer}>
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
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#FAFAFA',
  },
  header: {
    paddingTop: 60,
    paddingBottom: 32,
    paddingHorizontal: 24,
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
  statsContainer: {
    flexDirection: 'row',
    padding: 16,
    gap: 12,
  },
  section: {
    padding: 16,
  },
  sectionTitle: {
    fontSize: 18,
    fontWeight: '600',
    color: '#111827',
    marginBottom: 16,
  },
  actionsContainer: {
    gap: 12,
  },
  actionButton: {
    width: '100%',
  },
});

