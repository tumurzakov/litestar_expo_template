## timcrm-api@1.0.0

This generator creates TypeScript/JavaScript client that utilizes [axios](https://github.com/axios/axios). The generated Node module can be used in the following environments:

Environment
* Node.js
* Webpack
* Browserify

Language level
* ES5 - you must have a Promises/A+ library installed
* ES6

Module system
* CommonJS
* ES6 module system

It can be used in both TypeScript and JavaScript. In TypeScript, the definition will be automatically resolved via `package.json`. ([Reference](https://www.typescriptlang.org/docs/handbook/declaration-files/consumption.html))

### Building

To build and compile the typescript sources to javascript use:
```
npm install
npm run build
```

### Publishing

First build the package then run `npm publish`

### Consuming

navigate to the folder of your consuming project and run one of the following commands.

_published:_

```
npm install timcrm-api@1.0.0 --save
```

_unPublished (not recommended):_

```
npm install PATH_TO_GENERATED_PACKAGE --save
```

### Documentation for API Endpoints

All URIs are relative to *http://localhost*

Class | Method | HTTP request | Description
------------ | ------------- | ------------- | -------------
*CompaniesApi* | [**companiesCompanyIdDeleteCompany**](docs/CompaniesApi.md#companiescompanyiddeletecompany) | **DELETE** /companies/{company_id} | Delete a company
*CompaniesApi* | [**companiesCompanyIdGetCompany**](docs/CompaniesApi.md#companiescompanyidgetcompany) | **GET** /companies/{company_id} | Get a company by ID
*CompaniesApi* | [**companiesCompanyIdUpdateCompany**](docs/CompaniesApi.md#companiescompanyidupdatecompany) | **PUT** /companies/{company_id} | Update a company
*CompaniesApi* | [**companiesCreateCompany**](docs/CompaniesApi.md#companiescreatecompany) | **POST** /companies | Create a new company
*CompaniesApi* | [**companiesListCompanies**](docs/CompaniesApi.md#companieslistcompanies) | **GET** /companies | List all companies
*DefaultApi* | [**healthHealthCheck**](docs/DefaultApi.md#healthhealthcheck) | **GET** /health | HealthCheck


### Documentation For Models

 - [CompaniesListCompanies400Response](docs/CompaniesListCompanies400Response.md)
 - [CompanyListResponse](docs/CompanyListResponse.md)
 - [CompanyResponse](docs/CompanyResponse.md)
 - [CreateCompanyRequest](docs/CreateCompanyRequest.md)
 - [UpdateCompanyRequest](docs/UpdateCompanyRequest.md)


<a id="documentation-for-authorization"></a>
## Documentation For Authorization

Endpoints do not require authorization.

