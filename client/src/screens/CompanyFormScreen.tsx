import React, { useState, useEffect } from 'react';
import {
  View,
  Text,
  StyleSheet,
  ScrollView,
  TextInput,
  TouchableOpacity,
  ActivityIndicator,
  Alert,
  KeyboardAvoidingView,
  Platform,
} from 'react-native';
import { apiService } from '../services/apiService';

interface CompanyFormScreenProps {
  navigation: any;
  route: any;
}

export default function CompanyFormScreen({ navigation, route }: CompanyFormScreenProps) {
  const companyId = route?.params?.companyId;
  const isEdit = !!companyId;
  const [name, setName] = useState('');
  const [loading, setLoading] = useState(false);
  const [initialLoading, setInitialLoading] = useState(isEdit);

  useEffect(() => {
    if (isEdit) {
      loadCompany();
    }
  }, [companyId]);

  const loadCompany = async () => {
    try {
      const company = await apiService.getCompany(companyId);
      setName(company.name);
    } catch (err: any) {
      Alert.alert('Error', err.message || 'Failed to load company');
      navigation.goBack();
    } finally {
      setInitialLoading(false);
    }
  };

  const handleSubmit = async () => {
    if (!name.trim()) {
      Alert.alert('Validation Error', 'Company name is required');
      return;
    }

    setLoading(true);
    try {
      if (isEdit) {
        await apiService.updateCompany(companyId, name.trim());
      } else {
        await apiService.createCompany(name.trim());
      }
      navigation.goBack();
    } catch (err: any) {
      Alert.alert('Error', err.message || `Failed to ${isEdit ? 'update' : 'create'} company`);
    } finally {
      setLoading(false);
    }
  };

  if (initialLoading) {
    return (
      <View style={styles.centerContainer}>
        <ActivityIndicator size="large" color="#111827" />
        <Text style={styles.loadingText}>Loading...</Text>
      </View>
    );
  }

  return (
    <KeyboardAvoidingView
      style={styles.container}
      behavior={Platform.OS === 'ios' ? 'padding' : 'height'}
    >
      <ScrollView
        style={styles.scrollView}
        contentContainerStyle={styles.scrollContent}
        showsVerticalScrollIndicator={false}
        // Ensure content is accessible
        accessibilityLabel="Company Form"
      >
        {/* Header */}
        <View style={styles.header}>
          <Text style={styles.headerTitle}>
            {isEdit ? 'Edit Company' : 'Create Company'}
          </Text>
          <Text style={styles.headerSubtitle}>
            {isEdit ? 'Update company information' : 'Add a new company to your CRM'}
          </Text>
        </View>

        {/* Form Card */}
        <View style={styles.formCard}>
          <View style={styles.inputContainer}>
            <Text style={styles.label}>Company Name</Text>
            <TextInput
              testID="company-name-input"
              accessibilityLabel="Company Name Input"
              style={styles.input}
              value={name}
              onChangeText={setName}
              placeholder="Enter company name"
              placeholderTextColor="#9CA3AF"
              autoFocus={!isEdit}
            />
          </View>

          <TouchableOpacity
            testID={isEdit ? "update-company-button" : "create-company-button"}
            accessibilityLabel={isEdit ? "Update Company Button" : "Create Company Button"}
            accessibilityRole="button"
            style={[styles.submitButton, loading && styles.submitButtonDisabled]}
            onPress={handleSubmit}
            disabled={loading}
            // Web-specific props for better Playwright visibility
            accessible={true}
            accessibilityState={{ disabled: loading }}
          >
            {loading ? (
              <ActivityIndicator color="#FFFFFF" />
            ) : (
              <Text style={styles.submitButtonText}>
                {isEdit ? 'Update Company' : 'Create Company'}
              </Text>
            )}
          </TouchableOpacity>
        </View>
      </ScrollView>
    </KeyboardAvoidingView>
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
  scrollView: {
    flex: 1,
  },
  scrollContent: {
    flexGrow: 1,
  },
  header: {
    backgroundColor: '#FFFFFF',
    padding: 24,
    borderBottomWidth: 1,
    borderBottomColor: '#E5E7EB',
  },
  headerTitle: {
    fontSize: 24,
    fontWeight: '600',
    color: '#111827',
    marginBottom: 4,
  },
  headerSubtitle: {
    fontSize: 15,
    color: '#6B7280',
    fontWeight: '400',
  },
  formCard: {
    backgroundColor: '#FFFFFF',
    margin: 16,
    borderRadius: 10,
    padding: 24,
    borderWidth: 1,
    borderColor: '#E5E7EB',
  },
  inputContainer: {
    marginBottom: 24,
  },
  label: {
    fontSize: 13,
    fontWeight: '500',
    color: '#374151',
    marginBottom: 8,
    textTransform: 'uppercase',
    letterSpacing: 0.5,
  },
  input: {
    borderWidth: 1,
    borderColor: '#E5E7EB',
    borderRadius: 8,
    padding: 14,
    fontSize: 15,
    backgroundColor: '#FAFAFA',
    color: '#111827',
    fontWeight: '400',
  },
  submitButton: {
    backgroundColor: '#111827',
    paddingVertical: 14,
    borderRadius: 8,
    alignItems: 'center',
    justifyContent: 'center',
    // Ensure button is visible for Playwright - minimum touch target size
    minHeight: 44,
    minWidth: 120,
  },
  submitButtonDisabled: {
    opacity: 0.6,
  },
  submitButtonText: {
    color: '#FFFFFF',
    fontSize: 15,
    fontWeight: '500',
    textAlign: 'center',
  },
});
