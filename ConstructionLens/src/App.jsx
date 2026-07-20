import React from 'react';
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import Layout from './components/Layout';
import LandingLogin from './pages/LandingLogin';
import ExecutiveDashboard from './pages/ExecutiveDashboard';
import ProjectManager from './pages/ProjectManager';
import ProjectsPortfolio from './pages/ProjectsPortfolio';
import DocumentsRepository from './pages/DocumentsRepository';
import KnowledgeCopilot from './pages/KnowledgeCopilot';
import ComplianceAudits from './pages/ComplianceAudits';
import ScheduleRiskEngine from './pages/ScheduleRiskEngine';
import SupplyChainVisibility from './pages/SupplyChainVisibility';
import CommissioningQA from './pages/CommissioningQA';
import SitePhotos from './pages/SitePhotos';
import PricingPage from './pages/PricingPage';
import AIChat from './pages/AIChat';
import Reports from './pages/Reports';
import { useUser } from './context/UserContext';

const roleAccessMap = {
    'PROJECT DIRECTOR': ['/executive-dashboard', '/reports', '/knowledge-copilot', '/site-photos'],
    'PROJECT MANAGER': ['/project-manager', '/knowledge-copilot', '/compliance-audits', '/supply-chain-visibility', '/commissioning-qa', '/reports', '/executive-dashboard', '/documents-repository', '/site-photos'],
    'PLANNING ENGINEER': ['/schedule-risk-engine', '/reports', '/executive-dashboard', '/documents-repository', '/knowledge-copilot', '/site-photos'],
    'QA/QC ENGINEER': ['/compliance-audits', '/knowledge-copilot', '/reports', '/executive-dashboard', '/documents-repository', '/site-photos'],
    'COMMISSIONING ENGINEER': ['/commissioning-qa', '/knowledge-copilot', '/reports', '/executive-dashboard', '/documents-repository', '/site-photos'],
};

function RouteGuard({ hasSession, path, children, role }) {
    if (!hasSession) {
        return <Navigate to="/login" replace />;
    }

    const allowed = roleAccessMap[role] || [];
    if (path && !allowed.includes(path)) {
        return (
            <div className="mx-auto max-w-2xl rounded-[2rem] border border-zinc-200 bg-white p-8 shadow-sm">
                <p className="text-[10px] font-bold uppercase tracking-[0.35em] text-zinc-400">403 Forbidden</p>
                <h1 className="mt-2 text-3xl font-black tracking-tight text-zinc-950 uppercase">Unauthorized workspace</h1>
                <p className="mt-3 text-sm text-zinc-600">This role does not have access to that module. Switch roles from the login screen or use an allowed module.</p>
            </div>
        );
    }

    return children;
}

const moduleRouteMap = {
    'EXECUTIVE DASHBOARD': '/executive-dashboard',
    'PROJECT MANAGER': '/project-manager',
    'PROJECTS PORTFOLIO': '/projects-portfolio',
    'DOCUMENT REPOSITORY': '/documents-repository',
    'KNOWLEDGE COPILOT': '/knowledge-copilot',
    'COMPLIANCE AUDITS': '/compliance-audits',
    'SCHEDULE RISK ENGINE': '/schedule-risk-engine',
    'SUPPLY CHAIN VISIBILITY': '/supply-chain-visibility',
    'COMMISSIONING QA': '/commissioning-qa',
};

export default function App() {
    const { role } = useUser();
    const hasSession = Boolean(role);

    return (
        <Router>
            <Layout>
                <Routes>
                    <Route path="/" element={hasSession ? <Navigate to="/executive-dashboard" replace /> : <LandingLogin />} />
                    <Route path="/login" element={hasSession ? <Navigate to="/executive-dashboard" replace /> : <LandingLogin />} />
                    <Route path="/pricing" element={<PricingPage />} />
                    <Route path="/executive-dashboard" element={<RouteGuard hasSession={hasSession} role={role} path="/executive-dashboard"><ExecutiveDashboard /></RouteGuard>} />
                    <Route path="/project-manager" element={<RouteGuard hasSession={hasSession} role={role} path="/project-manager"><ProjectManager /></RouteGuard>} />
                    <Route path="/projects-portfolio" element={<RouteGuard hasSession={hasSession} role={role} path="/projects-portfolio"><ProjectsPortfolio /></RouteGuard>} />
                    <Route path="/documents-repository" element={<RouteGuard hasSession={hasSession} role={role} path="/documents-repository"><DocumentsRepository /></RouteGuard>} />
                    <Route path="/knowledge-copilot" element={<RouteGuard hasSession={hasSession} role={role} path="/knowledge-copilot"><KnowledgeCopilot /></RouteGuard>} />
                    <Route path="/compliance-audits" element={<RouteGuard hasSession={hasSession} role={role} path="/compliance-audits"><ComplianceAudits /></RouteGuard>} />
                    <Route path="/schedule-risk-engine" element={<RouteGuard hasSession={hasSession} role={role} path="/schedule-risk-engine"><ScheduleRiskEngine /></RouteGuard>} />
                    <Route path="/supply-chain-visibility" element={<RouteGuard hasSession={hasSession} role={role} path="/supply-chain-visibility"><SupplyChainVisibility /></RouteGuard>} />
                    <Route path="/commissioning-qa" element={<RouteGuard hasSession={hasSession} role={role} path="/commissioning-qa"><CommissioningQA /></RouteGuard>} />
                    <Route path="/site-photos" element={<RouteGuard hasSession={hasSession} role={role} path="/site-photos"><SitePhotos /></RouteGuard>} />
                    <Route path="/chat" element={<RouteGuard hasSession={hasSession} role={role} path="/knowledge-copilot"><AIChat /></RouteGuard>} />
                    <Route path="/reports" element={<RouteGuard hasSession={hasSession} role={role} path="/reports"><Reports /></RouteGuard>} />
                    <Route path="*" element={<Navigate to={hasSession ? moduleRouteMap['EXECUTIVE DASHBOARD'] : '/login'} replace />} />
                </Routes>
            </Layout>
        </Router>
    );
}
