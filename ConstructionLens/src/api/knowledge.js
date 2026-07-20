import { client } from './client';

export const knowledgeApi = {
    query: (query, filters = {}) => client.post('/knowledge/query', { query, filters }),
    submitFeedback: (conversationId, messageId, feedbackType, comments = '') =>
        client.post('/knowledge/feedback', {
            conversation_id: conversationId,
            message_id: messageId,
            feedback_type: feedbackType,
            comments
        }),
    getDictionary: () => client.get('/knowledge/dictionary'),
};
