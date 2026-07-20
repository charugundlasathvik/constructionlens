import React, { createContext, useContext, useState } from 'react';

const WorkspaceContext = createContext();

const projectsList = [
    {
        id: 'houston-dc-01',
        name: 'Houston Hyperscale DC-01',
        location: 'Houston, Texas',
        tier: 'Tier IV',
        handoverDate: '2026-08-24',
        status: 'Commissioning Stage 2',
        healthScore: 78,
    },
    {
        id: 'dublin-dc-03',
        name: 'Dublin Hyperscale DC-03',
        location: 'Dublin, Ireland',
        tier: 'Tier III',
        handoverDate: '2026-12-15',
        status: 'Procurement Pipeline',
        healthScore: 92,
    }
];

export const WorkspaceProvider = ({ children }) => {
    const [currentProjectId, setCurrentProjectId] = useState(() => {
        return localStorage.getItem('currentProjectId') || 'houston-dc-01';
    });

    const currentProject = projectsList.find(p => p.id === currentProjectId) || projectsList[0];

    const selectProject = (projectId) => {
        setCurrentProjectId(projectId);
        localStorage.setItem('currentProjectId', projectId);
    };

    return (
        <WorkspaceContext.Provider value={{ currentProjectId, currentProject, projectsList, selectProject }}>
            {children}
        </WorkspaceContext.Provider>
    );
};

export const useWorkspace = () => useContext(WorkspaceContext);
