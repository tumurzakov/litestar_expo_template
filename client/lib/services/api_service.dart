import 'package:timcrm_api/api.dart';
import '../models/company.dart';

class PaginatedCompaniesResult {
  final List<Company> companies;
  final int total;
  final int page;
  final int pageSize;
  final int totalPages;

  PaginatedCompaniesResult({
    required this.companies,
    required this.total,
    required this.page,
    required this.pageSize,
    required this.totalPages,
  });
}

class ApiService {
  // Use relative URL for API calls (nginx will proxy /api/ to backend)
  final String baseUrl = '/api';
  late final CompaniesApi _api;

  ApiService() {
    final apiClient = ApiClient(basePath: baseUrl);
    _api = CompaniesApi(apiClient);
  }

  Future<PaginatedCompaniesResult> getCompanies({
    int page = 1,
    int pageSize = 20,
  }) async {
    try {
      final response = await _api.companiesListCompanies(
        page: page,
        pageSize: pageSize,
    );
      if (response == null) {
        return PaginatedCompaniesResult(
          companies: [],
          total: 0,
          page: page,
          pageSize: pageSize,
          totalPages: 0,
        );
      }
      return PaginatedCompaniesResult(
        companies: response.companies
            .map((c) => Company(id: c.id, name: c.name))
            .toList(),
        total: response.total,
        page: response.page,
        pageSize: response.pageSize,
        totalPages: response.totalPages,
      );
    } catch (e) {
      throw Exception('Failed to load companies: $e');
    }
  }

  Future<Company> getCompany(String id) async {
    try {
      final response = await _api.companiesCompanyIdGetCompany(id);
      if (response == null) {
        throw Exception('Company not found');
      }
      return Company(id: response.id, name: response.name);
    } catch (e) {
      throw Exception('Failed to load company: $e');
    }
  }

  Future<void> createCompany(String name) async {
    try {
      final request = CreateCompanyRequest(name: name);
      await _api.companiesCreateCompany(request);
      // Create doesn't return body, so we don't return anything
    } catch (e) {
      throw Exception('Failed to create company: $e');
    }
  }

  Future<void> updateCompany(String id, String name) async {
    try {
      final request = UpdateCompanyRequest(name: name);
      await _api.companiesCompanyIdUpdateCompany(id, request);
      // Update doesn't return body, so we don't return anything
    } catch (e) {
      throw Exception('Failed to update company: $e');
    }
  }

  Future<void> deleteCompany(String id) async {
    try {
      await _api.companiesCompanyIdDeleteCompany(id);
    } catch (e) {
      throw Exception('Failed to delete company: $e');
    }
  }
}
