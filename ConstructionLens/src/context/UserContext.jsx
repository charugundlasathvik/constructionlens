import React, { createContext, useContext, useState } from 'react';

export const UserContext = createContext();

export const UserProvider = ({ children }) => {
    const [role, setRole] = useState(localStorage.getItem('role') || '');
    const [profile, setProfile] = useState(() => {
        const storedProfile = localStorage.getItem('profile');
        return storedProfile
            ? JSON.parse(storedProfile)
            : {
                name: 'Administrator',
                email: 'epc-admin@cl.intel',
                title: 'Console Operator',
                department: 'Platform Administration',
            };
    });

    const setRoleAndStore = (newRole) => {
        setRole(newRole);
        localStorage.setItem('role', newRole);
    };

    const clearRole = () => {
        setRole('');
        localStorage.removeItem('role');
    };

    const clearSession = () => {
        clearRole();
    };

    const updateProfile = (nextProfile) => {
        setProfile(nextProfile);
        localStorage.setItem('profile', JSON.stringify(nextProfile));
    };

    return (
        <UserContext.Provider value={{ role, setRole: setRoleAndStore, clearRole, clearSession, profile, updateProfile }}>
            {children}
        </UserContext.Provider>
    );
};

export const useUser = () => useContext(UserContext);
