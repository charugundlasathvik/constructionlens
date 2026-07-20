import { client } from './client';

export const complianceApi = {
    analyze: (specId, submittalId) => client.post('/compliance/analyze', { 
        spec_document_id: specId, 
        vendor_document_id: submittalId,
        scope: "UPS and cooling submittal audit"
    }),
};
