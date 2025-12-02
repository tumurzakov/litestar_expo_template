# CompanyListResponse


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**companies** | [**Array&lt;CompanyResponse&gt;**](CompanyResponse.md) | List of companies | [default to undefined]
**total** | **number** | Total number of companies | [default to undefined]
**page** | **number** | Current page number | [default to undefined]
**page_size** | **number** | Number of items per page | [default to undefined]
**total_pages** | **number** | Total number of pages | [default to undefined]

## Example

```typescript
import { CompanyListResponse } from 'timcrm-api';

const instance: CompanyListResponse = {
    companies,
    total,
    page,
    page_size,
    total_pages,
};
```

[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)
