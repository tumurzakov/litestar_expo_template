import { CompaniesApi } from '../generated/api/api/companies-api';
import { Configuration } from '../generated/api/configuration';
import { CompanyListResponse, CompanyResponse, CreateCompanyRequest, UpdateCompanyRequest } from '../generated/api/models';

const API_BASE_URL = process.env.EXPO_PUBLIC_API_URL || '/api';

const configuration = new Configuration({
  basePath: API_BASE_URL,
});

const companiesApi = new CompaniesApi(configuration);

export interface PaginatedCompanies {
  companies: CompanyResponse[];
  total: number;
  page: number;
  pageSize: number;
  totalPages: number;
}

export const apiService = {
  async getCompanies(page: number = 1, pageSize: number = 20): Promise<PaginatedCompanies> {
    const response = await companiesApi.companiesListCompanies(page, pageSize);
    return {
      companies: response.data.companies || [],
      total: response.data.total || 0,
      page: response.data.page || 1,
      pageSize: response.data.pageSize || 20,
      totalPages: response.data.totalPages || 1,
    };
  },

  async getCompany(id: string): Promise<CompanyResponse> {
    const response = await companiesApi.companiesCompanyIdGetCompany(id);
    return response.data;
  },

  async createCompany(name: string): Promise<void> {
    const request: CreateCompanyRequest = { name };
    await companiesApi.companiesCreateCompany(request);
  },

  async updateCompany(id: string, name: string): Promise<void> {
    const request: UpdateCompanyRequest = { name };
    await companiesApi.companiesCompanyIdUpdateCompany(id, request);
  },

  async deleteCompany(id: string): Promise<void> {
    await companiesApi.companiesCompanyIdDeleteCompany(id);
  },
};

