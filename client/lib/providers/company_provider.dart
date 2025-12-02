import 'package:flutter/foundation.dart';
import '../models/company.dart';
import '../services/api_service.dart';

class CompanyProvider with ChangeNotifier {
  final ApiService _apiService = ApiService();
  List<Company> _companies = [];
  bool _isLoading = false;
  String? _error;
  int _currentPage = 1;
  int _pageSize = 20;
  int _total = 0;
  int _totalPages = 0;

  List<Company> get companies => _companies;
  bool get isLoading => _isLoading;
  String? get error => _error;
  int get currentPage => _currentPage;
  int get pageSize => _pageSize;
  int get total => _total;
  int get totalPages => _totalPages;
  bool get hasMore => _currentPage < _totalPages;

  Future<void> loadCompanies({int? page, bool append = false}) async {
    _isLoading = true;
    _error = null;
    if (page != null) {
      _currentPage = page;
    }
    notifyListeners();

    try {
      final result = await _apiService.getCompanies(
        page: _currentPage,
        pageSize: _pageSize,
      );
      if (append) {
        _companies.addAll(result.companies);
      } else {
        _companies = result.companies;
      }
      _total = result.total;
      _totalPages = result.totalPages;
      _currentPage = result.page;
      _error = null;
    } catch (e) {
      _error = e.toString();
    } finally {
      _isLoading = false;
      notifyListeners();
    }
  }

  Future<void> loadNextPage() async {
    if (hasMore && !_isLoading) {
      await loadCompanies(page: _currentPage + 1, append: true);
    }
  }

  Future<void> refresh() async {
    await loadCompanies(page: 1);
  }

  Future<void> createCompany(String name) async {
    _isLoading = true;
    _error = null;
    notifyListeners();

    try {
      await _apiService.createCompany(name);
      // Reload companies after creation since create doesn't return the created company
      await refresh();
      _error = null;
    } catch (e) {
      _error = e.toString();
    } finally {
      _isLoading = false;
      notifyListeners();
    }
  }

  Future<void> updateCompany(String id, String name) async {
    _isLoading = true;
    _error = null;
    notifyListeners();

    try {
      await _apiService.updateCompany(id, name);
      // Reload companies after update since update doesn't return the updated company
      await refresh();
      _error = null;
    } catch (e) {
      _error = e.toString();
    } finally {
      _isLoading = false;
      notifyListeners();
    }
  }

  Future<void> deleteCompany(String id) async {
    _isLoading = true;
    _error = null;
    notifyListeners();

    try {
      await _apiService.deleteCompany(id);
      _companies.removeWhere((c) => c.id == id);
      _error = null;
    } catch (e) {
      _error = e.toString();
    } finally {
      _isLoading = false;
      notifyListeners();
    }
  }
}

