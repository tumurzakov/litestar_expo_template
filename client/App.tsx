import React from 'react';
import { NavigationContainer } from '@react-navigation/native';
import { createNativeStackNavigator } from '@react-navigation/native-stack';
import { StatusBar } from 'expo-status-bar';
import { StyleSheet, TouchableOpacity, Text } from 'react-native';
import DashboardScreen from './src/screens/DashboardScreen';
import CompanyListScreen from './src/screens/CompanyListScreen';
import CompanyFormScreen from './src/screens/CompanyFormScreen';
import CompanyDetailScreen from './src/screens/CompanyDetailScreen';

const Stack = createNativeStackNavigator();

export default function App() {
  return (
    <NavigationContainer>
      <StatusBar style="dark" />
      <Stack.Navigator
        initialRouteName="Dashboard"
        screenOptions={{
          headerStyle: {
            backgroundColor: '#FFFFFF',
          },
          headerTintColor: '#111827',
          headerTitleStyle: {
            fontWeight: '600',
            fontSize: 18,
          },
          headerShadowVisible: false,
          headerBorderBottomWidth: 1,
          headerBorderBottomColor: '#E5E7EB',
        }}
      >
        <Stack.Screen
          name="Dashboard"
          component={DashboardScreen}
          options={{
            title: 'TimCRM',
            headerShown: true,
          }}
        />
        <Stack.Screen
          name="CompanyList"
          component={CompanyListScreen}
          options={({ navigation }) => ({
            title: 'Companies',
            headerRight: () => (
              <TouchableOpacity
                testID="header-add-button"
                accessibilityLabel="Add Company Button"
                accessibilityRole="button"
                style={styles.addButton}
                onPress={() => navigation.navigate('CompanyForm')}
              >
                <Text style={styles.addButtonText}>+ Add</Text>
              </TouchableOpacity>
            ),
          })}
        />
        <Stack.Screen
          name="CompanyForm"
          component={CompanyFormScreen}
          options={({ route }) => ({
            title: route?.params?.companyId ? 'Edit Company' : 'Create Company',
            headerShown: true,
          })}
        />
        <Stack.Screen
          name="CompanyDetail"
          component={CompanyDetailScreen}
          options={{
            title: 'Company Details',
            headerShown: true,
          }}
        />
      </Stack.Navigator>
    </NavigationContainer>
  );
}

const styles = StyleSheet.create({
  addButton: {
    marginRight: 8,
    paddingHorizontal: 12,
    paddingVertical: 6,
    // Ensure button is visible for Playwright
    minHeight: 44,
    justifyContent: 'center',
    alignItems: 'center',
  },
  addButtonText: {
    color: '#111827',
    fontSize: 15,
    fontWeight: '500',
    textAlign: 'center',
  },
});
