# CompaniesApi

All URIs are relative to *http://localhost*

|Method | HTTP request | Description|
|------------- | ------------- | -------------|
|[**companiesCompanyIdDeleteCompany**](#companiescompanyiddeletecompany) | **DELETE** /companies/{company_id} | Delete a company|
|[**companiesCompanyIdGetCompany**](#companiescompanyidgetcompany) | **GET** /companies/{company_id} | Get a company by ID|
|[**companiesCompanyIdUpdateCompany**](#companiescompanyidupdatecompany) | **PUT** /companies/{company_id} | Update a company|
|[**companiesCreateCompany**](#companiescreatecompany) | **POST** /companies | Create a new company|
|[**companiesListCompanies**](#companieslistcompanies) | **GET** /companies | List all companies|

# **companiesCompanyIdDeleteCompany**
> companiesCompanyIdDeleteCompany()

Deletes a company by its unique identifier

### Example

```typescript
import {
    CompaniesApi,
    Configuration
} from 'timcrm-api';

const configuration = new Configuration();
const apiInstance = new CompaniesApi(configuration);

let companyId: string; // (default to undefined)

const { status, data } = await apiInstance.companiesCompanyIdDeleteCompany(
    companyId
);
```

### Parameters

|Name | Type | Description  | Notes|
|------------- | ------------- | ------------- | -------------|
| **companyId** | [**string**] |  | defaults to undefined|


### Return type

void (empty response body)

### Authorization

No authorization required

### HTTP request headers

 - **Content-Type**: Not defined
 - **Accept**: application/json


### HTTP response details
| Status code | Description | Response headers |
|-------------|-------------|------------------|
|**204** | Request fulfilled, nothing follows |  -  |
|**400** | Bad request syntax or unsupported method |  -  |

[[Back to top]](#) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to Model list]](../README.md#documentation-for-models) [[Back to README]](../README.md)

# **companiesCompanyIdGetCompany**
> CompanyResponse companiesCompanyIdGetCompany()

Retrieves a company by its unique identifier

### Example

```typescript
import {
    CompaniesApi,
    Configuration
} from 'timcrm-api';

const configuration = new Configuration();
const apiInstance = new CompaniesApi(configuration);

let companyId: string; // (default to undefined)

const { status, data } = await apiInstance.companiesCompanyIdGetCompany(
    companyId
);
```

### Parameters

|Name | Type | Description  | Notes|
|------------- | ------------- | ------------- | -------------|
| **companyId** | [**string**] |  | defaults to undefined|


### Return type

**CompanyResponse**

### Authorization

No authorization required

### HTTP request headers

 - **Content-Type**: Not defined
 - **Accept**: application/json


### HTTP response details
| Status code | Description | Response headers |
|-------------|-------------|------------------|
|**200** | Request fulfilled, document follows |  -  |
|**400** | Bad request syntax or unsupported method |  -  |

[[Back to top]](#) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to Model list]](../README.md#documentation-for-models) [[Back to README]](../README.md)

# **companiesCompanyIdUpdateCompany**
> companiesCompanyIdUpdateCompany(updateCompanyRequest)

Updates an existing company\'s information

### Example

```typescript
import {
    CompaniesApi,
    Configuration,
    UpdateCompanyRequest
} from 'timcrm-api';

const configuration = new Configuration();
const apiInstance = new CompaniesApi(configuration);

let companyId: string; // (default to undefined)
let updateCompanyRequest: UpdateCompanyRequest; //

const { status, data } = await apiInstance.companiesCompanyIdUpdateCompany(
    companyId,
    updateCompanyRequest
);
```

### Parameters

|Name | Type | Description  | Notes|
|------------- | ------------- | ------------- | -------------|
| **updateCompanyRequest** | **UpdateCompanyRequest**|  | |
| **companyId** | [**string**] |  | defaults to undefined|


### Return type

void (empty response body)

### Authorization

No authorization required

### HTTP request headers

 - **Content-Type**: application/json
 - **Accept**: application/json


### HTTP response details
| Status code | Description | Response headers |
|-------------|-------------|------------------|
|**200** | Request fulfilled, document follows |  -  |
|**400** | Bad request syntax or unsupported method |  -  |

[[Back to top]](#) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to Model list]](../README.md#documentation-for-models) [[Back to README]](../README.md)

# **companiesCreateCompany**
> companiesCreateCompany(createCompanyRequest)

Creates a new company and returns no content on success

### Example

```typescript
import {
    CompaniesApi,
    Configuration,
    CreateCompanyRequest
} from 'timcrm-api';

const configuration = new Configuration();
const apiInstance = new CompaniesApi(configuration);

let createCompanyRequest: CreateCompanyRequest; //

const { status, data } = await apiInstance.companiesCreateCompany(
    createCompanyRequest
);
```

### Parameters

|Name | Type | Description  | Notes|
|------------- | ------------- | ------------- | -------------|
| **createCompanyRequest** | **CreateCompanyRequest**|  | |


### Return type

void (empty response body)

### Authorization

No authorization required

### HTTP request headers

 - **Content-Type**: application/json
 - **Accept**: application/json


### HTTP response details
| Status code | Description | Response headers |
|-------------|-------------|------------------|
|**201** | Document created, URL follows |  -  |
|**400** | Bad request syntax or unsupported method |  -  |

[[Back to top]](#) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to Model list]](../README.md#documentation-for-models) [[Back to README]](../README.md)

# **companiesListCompanies**
> CompanyListResponse companiesListCompanies()

Retrieves a paginated list of all companies

### Example

```typescript
import {
    CompaniesApi,
    Configuration
} from 'timcrm-api';

const configuration = new Configuration();
const apiInstance = new CompaniesApi(configuration);

let page: number; // (optional) (default to 1)
let pageSize: number; // (optional) (default to 20)

const { status, data } = await apiInstance.companiesListCompanies(
    page,
    pageSize
);
```

### Parameters

|Name | Type | Description  | Notes|
|------------- | ------------- | ------------- | -------------|
| **page** | [**number**] |  | (optional) defaults to 1|
| **pageSize** | [**number**] |  | (optional) defaults to 20|


### Return type

**CompanyListResponse**

### Authorization

No authorization required

### HTTP request headers

 - **Content-Type**: Not defined
 - **Accept**: application/json


### HTTP response details
| Status code | Description | Response headers |
|-------------|-------------|------------------|
|**200** | Request fulfilled, document follows |  -  |
|**400** | Bad request syntax or unsupported method |  -  |

[[Back to top]](#) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to Model list]](../README.md#documentation-for-models) [[Back to README]](../README.md)

