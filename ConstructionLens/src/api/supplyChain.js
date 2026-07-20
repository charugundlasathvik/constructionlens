import { client } from './client';

export const supplyChainApi = {
    analyze: (items, suppliers, shipments, current_date, schedule_activities, backup_suppliers = [], sync_count = 0) => 
        client.post('/supply-chain/analyze', { items, suppliers, shipments, current_date, schedule_activities, backup_suppliers, sync_count }),
};
