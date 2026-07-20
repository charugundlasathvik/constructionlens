import { client } from './client';

export const scheduleApi = {
    analyze: (activities, current_date, procurement_delays = [], pending_documents = []) => 
        client.post('/schedule/analyze', { activities, current_date, procurement_delays, pending_documents }),
    simulate: (activities, delay_inputs = {}, duration_modifiers = {}) => 
        client.post('/schedule/simulate', { activities, delay_inputs, duration_modifiers }),
};
