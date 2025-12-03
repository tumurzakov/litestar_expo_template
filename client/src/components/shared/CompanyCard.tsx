import React from 'react';
import { View, Text, StyleSheet, TouchableOpacity } from 'react-native';
import { CompanyResponse } from '../../generated/api';

interface CompanyCardProps {
  company: CompanyResponse;
  onPress: () => void;
}

export function CompanyCard({ company, onPress }: CompanyCardProps) {
  return (
    <TouchableOpacity
      testID={`company-item-${company.id}`}
      accessibilityLabel={`Company ${company.name}`}
      accessibilityRole="button"
      style={styles.card}
      onPress={onPress}
      activeOpacity={0.7}
    >
      <View style={styles.content}>
        <View style={styles.info}>
          <Text testID={`company-name-${company.id}`} style={styles.name}>
            {company.name}
          </Text>
          <Text style={styles.id}>{company.id.slice(0, 8)}...</Text>
        </View>
        <Text style={styles.chevron}>›</Text>
      </View>
    </TouchableOpacity>
  );
}

const styles = StyleSheet.create({
  card: {
    backgroundColor: '#FFFFFF',
    borderRadius: 10,
    marginBottom: 8,
    borderWidth: 1,
    borderColor: '#E5E7EB',
  },
  content: {
    flexDirection: 'row',
    alignItems: 'center',
    padding: 16,
  },
  info: {
    flex: 1,
  },
  name: {
    fontSize: 16,
    fontWeight: '500',
    color: '#111827',
    marginBottom: 4,
  },
  id: {
    fontSize: 13,
    color: '#9CA3AF',
    fontWeight: '400',
  },
  chevron: {
    fontSize: 20,
    color: '#D1D5DB',
    fontWeight: '300',
  },
});

