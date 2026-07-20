import { client } from './client';

export const commissioningApi = {
    evaluate: (systems, tests, current_date, schedule_activities, mock_doc_statuses = {}) => 
        client.post('/commissioning/evaluate', { systems, tests, current_date, schedule_activities, mock_doc_statuses }),
};
