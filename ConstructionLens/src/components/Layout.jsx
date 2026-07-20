import React, { useState } from 'react';
import { NavLink, useLocation, useNavigate } from 'react-router-dom';
import {
    LayoutDashboard,
    FolderKanban,
    FolderSearch,
    MessageSquare,
    LogOut,
    BellRing,
    Menu,
    X,
    FileBarChart2,
    PencilLine,
    UserCircle2,
    Mail,
    BriefcaseBusiness,
    Save,
    ScanSearch,
    Radar,
    MapPinned,
    Workflow,
    Camera
} from 'lucide-react';
import { useUser } from '../context/UserContext';
import { useWorkspace } from '../context/WorkspaceContext';

export default function Layout({ children }) {
    const [sidebarOpen, setSidebarOpen] = useState(false);
    const [profileEditorOpen, setProfileEditorOpen] = useState(false);
    const location = useLocation();
    const navigate = useNavigate();
    const { role, profile, updateProfile, clearRole } = useUser();
    const { currentProject, projectsList, selectProject } = useWorkspace();
    const [draftProfile, setDraftProfile] = useState(profile);

    // Highlight only navigation links, do not wrap the Landing page in this overall sidebar layout
    if (location.pathname === '/' || location.pathname === '/login') {
        return <>{children}</>;
    }

    const roleNavMap = {
        'PROJECT DIRECTOR': ['/executive-dashboard', '/reports', '/knowledge-copilot', '/site-photos'],
        'PROJECT MANAGER': ['/project-manager', '/knowledge-copilot', '/compliance-audits', '/supply-chain-visibility', '/commissioning-qa', '/reports', '/documents-repository', '/site-photos'],
        'PLANNING ENGINEER': ['/schedule-risk-engine', '/reports', '/documents-repository', '/knowledge-copilot', '/site-photos'],
        'QA/QC ENGINEER': ['/compliance-audits', '/knowledge-copilot', '/reports', '/documents-repository', '/site-photos'],
        'COMMISSIONING ENGINEER': ['/commissioning-qa', '/knowledge-copilot', '/reports', '/documents-repository', '/site-photos'],
    };

    const navItems = [
        { name: 'Executive Dashboard', path: '/executive-dashboard', icon: LayoutDashboard },
        { name: 'Project Manager', path: '/project-manager', icon: BriefcaseBusiness },
        { name: 'Projects Portfolio', path: '/projects-portfolio', icon: FolderKanban },
        { name: 'Document Repository', path: '/documents-repository', icon: FolderSearch },
        { name: 'Site Photos', path: '/site-photos', icon: Camera },
        { name: 'Knowledge Copilot', path: '/knowledge-copilot', icon: MessageSquare },
        { name: 'Compliance Audits', path: '/compliance-audits', icon: ScanSearch },
        { name: 'Schedule Risk Engine', path: '/schedule-risk-engine', icon: Radar },
        { name: 'Supply Chain Visibility', path: '/supply-chain-visibility', icon: MapPinned },
        { name: 'Commissioning QA', path: '/commissioning-qa', icon: Workflow },
        { name: 'Reports', path: '/reports', icon: FileBarChart2 },
    ].filter((item) => (roleNavMap[role] || []).includes(item.path));

    const handleLogout = () => {
        setSidebarOpen(false);
        setProfileEditorOpen(false);
        clearRole();
        navigate('/login', { replace: true });
    };

    const openProfileEditor = () => {
        setDraftProfile(profile);
        setProfileEditorOpen(true);
    };

    const saveProfile = (e) => {
        e.preventDefault();
        updateProfile(draftProfile);
        setProfileEditorOpen(false);
    };

    return (
        <div className="min-h-screen bg-brand-lightBg flex flex-col md:flex-row">
            {/* Mobile Header Bar */}
            <header className="md:hidden bg-brand-dark text-white px-4 py-3.5 flex items-center justify-between z-30 shadow-md">
                <div className="flex items-center gap-2.5">
                    <img src="/Logo.jpg" alt="Logo" className="h-8 w-8 rounded-lg object-contain bg-white p-0.5" />
                    <span className="font-extrabold text-sm tracking-wider font-mono">CONSTRUCTION LENS</span>
                </div>
                <button
                    onClick={() => setSidebarOpen(!sidebarOpen)}
                    className="p-1 rounded-md text-zinc-300 hover:text-white"
                >
                    {sidebarOpen ? <X className="h-6 w-6" /> : <Menu className="h-6 w-6" />}
                </button>
            </header>

            {/* Sidebar Navigation */}
            <aside className={`
        fixed inset-y-0 left-0 z-40 w-72 bg-brand-dark text-white flex flex-col justify-between transition-transform duration-300 ease-in-out border-r border-zinc-800
        md:translate-x-0 md:static md:h-screen
        ${sidebarOpen ? 'translate-x-0' : '-translate-x-full'}
      `}>
                <div className="flex flex-col">
                    {/* Logo Brand Header */}
                    <div className="p-6 md:p-8 border-b border-zinc-850 flex items-center gap-3">
                        <img src="/Logo.jpg" alt="Logo" className="h-10 w-10 rounded-xl object-contain bg-white p-1 shadow-[0_0_15px_rgba(198,255,51,0.25)]" />
                        <div>
                            <h1 className="font-black text-base tracking-wider leading-none text-white">
                                CONSTRUCTION<span className="text-brand-lime">LENS</span>
                            </h1>
                            <p className="text-[10px] text-zinc-400 font-mono tracking-widest mt-1 uppercase">DATA CENTRE EPC</p>
                        </div>
                    </div>

                    {/* Project Selector Dropdown */}
                    <div className="px-6 py-4 border-b border-zinc-850">
                        <span className="text-[10px] font-bold text-zinc-500 uppercase tracking-widest block mb-2 px-1">
                            ACTIVE WORKSPACE
                        </span>
                        <select
                            value={currentProject.id}
                            onChange={(e) => selectProject(e.target.value)}
                            className="w-full rounded-xl border border-zinc-800 bg-zinc-950 px-3.5 py-2.5 text-xs font-bold text-white outline-none focus:border-brand-violet transition-colors"
                        >
                            {projectsList.map((project) => (
                                <option key={project.id} value={project.id}>
                                    {project.name}
                                </option>
                            ))}
                        </select>
                    </div>

                    {/* Navigation Links */}
                    <nav className="p-4 md:p-6 space-y-1.5 flex-1">
                        <span className="text-[10px] font-bold text-zinc-500 uppercase tracking-widest block mb-4 px-3">
                            PLATFORM CONSOLE
                        </span>
                        {navItems.map((item) => {
                            const Icon = item.icon;
                            const isActive = location.pathname === item.path;
                            return (
                                <NavLink
                                    key={item.path}
                                    to={item.path}
                                    onClick={() => setSidebarOpen(false)}
                                    className={`
                    flex items-center gap-3.5 px-4 py-3 rounded-xl text-sm font-semibold tracking-wide transition-all duration-200
                    ${isActive
                                            ? 'bg-brand-violet text-white shadow-[0_4px_12px_rgba(125,57,235,0.3)]'
                                            : 'text-zinc-400 hover:text-white hover:bg-zinc-900/60'
                                        }
                  `}
                                >
                                    <Icon className={`h-4.5 w-4.5 transition-transform duration-300 ${isActive ? 'scale-110' : 'text-zinc-500'}`} />
                                    {item.name}
                                </NavLink>
                            );
                        })}
                    </nav>
                </div>

                {/* User Account / Footer Summary */}
                <div className="p-6 border-t border-zinc-900 space-y-4">
                    <div className="flex items-center gap-3 p-2.5 rounded-xl bg-zinc-900/50 border border-zinc-800">
                        <img src="/Logo.jpg" alt="Logo" className="h-9 w-9 rounded-full object-contain border border-brand-violet/40 bg-white p-0.5" />
                        <div className="overflow-hidden">
                            <p className="text-xs font-bold leading-none truncate text-white">{profile.name}</p>
                            <p className="text-[10px] text-zinc-400 truncate font-mono mt-1">{profile.email}</p>
                        </div>
                    </div>

                    <div className="grid grid-cols-2 gap-2">
                        <button
                            onClick={openProfileEditor}
                            className="inline-flex items-center justify-center gap-2 rounded-xl border border-zinc-800 px-3 py-2.5 text-xs font-bold font-mono tracking-wider text-zinc-400 transition-all duration-200 hover:border-zinc-700 hover:bg-zinc-900/30 hover:text-white"
                        >
                            <PencilLine className="h-3.5 w-3.5" />
                            EDIT PROFILE
                        </button>

                        <button
                            onClick={handleLogout}
                            className="inline-flex items-center justify-center gap-2 rounded-xl border border-zinc-800 px-3 py-2.5 text-xs font-bold font-mono tracking-wider text-zinc-400 transition-all duration-200 hover:border-zinc-700 hover:bg-zinc-900/30 hover:text-white"
                        >
                            <LogOut className="h-3.5 w-3.5" />
                            EXIT CONSOLE
                        </button>
                    </div>

                    <div className="rounded-2xl border border-zinc-800 bg-zinc-950/60 p-3 text-[10px] uppercase tracking-[0.28em] text-zinc-500">
                        <div className="flex items-center justify-between">
                            <span>Active role</span>
                            <span className="text-brand-lime">{role || 'NONE'}</span>
                        </div>
                    </div>
                </div>
            </aside>

            {/* Mobile Drawer Backdrop */}
            {sidebarOpen && (
                <div
                    onClick={() => setSidebarOpen(false)}
                    className="fixed inset-0 z-30 bg-black/60 backdrop-blur-sm md:hidden"
                />
            )}

            {/* Main Content Area */}
            <main className="flex-1 flex flex-col md:h-screen md:overflow-y-auto">
                {/* Top Status Bar indicator */}
                <div className="hidden md:flex bg-white/75 backdrop-blur border-b border-zinc-150 py-3.5 px-8 justify-between items-center z-10 shrink-0">
                    <div className="flex items-center gap-4 text-xs font-semibold text-zinc-500">
                        <span className="flex items-center gap-1.5">
                            <span className="h-2 w-2 rounded-full bg-emerald-500 animate-pulse"></span>
                            API Integration Status: <strong className="text-zinc-800 font-mono">CONNECTED</strong>
                        </span>
                        <span className="text-zinc-350">|</span>
                        <span>Workspace: <strong className="text-zinc-850">ConstructionLens</strong></span>
                    </div>

                    <div className="flex items-center gap-3">
                        <button className="inline-flex items-center gap-2 rounded-full border border-zinc-200 bg-white px-3 py-1.5 text-xs font-bold text-zinc-600 hover:border-brand-violet hover:text-brand-violet transition-colors">
                            <BellRing className="h-3.5 w-3.5" />
                            Alerts Panel
                        </button>
                        <div className="flex items-center gap-1 bg-brand-lime/10 border border-brand-lime/40 text-brand-dark px-2.5 py-1 rounded-full text-xs font-mono font-bold">
                            LIVE MODULES ACTIVE
                        </div>
                    </div>
                </div>

                {/* Content Wrapper */}
                <div className="p-6 md:p-8 flex-1">
                    {children}
                </div>
            </main>

            {profileEditorOpen && (
                <div className="fixed inset-0 z-50 flex items-start justify-center overflow-y-auto bg-black/60 px-4 py-6 backdrop-blur-sm sm:items-center sm:py-4">
                    <div className="w-full max-w-xl rounded-[2rem] border border-white/60 bg-white p-5 shadow-[0_30px_80px_rgba(0,0,0,0.25)] max-h-[calc(100vh-3rem)] overflow-y-auto sm:p-6">
                        <div className="flex items-center justify-between border-b border-zinc-200 pb-4">
                            <div>
                                <p className="text-[10px] font-bold uppercase tracking-[0.35em] text-zinc-400">Account Profile</p>
                                <h3 className="mt-1 text-2xl font-black tracking-tight text-zinc-950">Edit console identity</h3>
                            </div>
                            <button
                                onClick={() => setProfileEditorOpen(false)}
                                className="rounded-full border border-zinc-200 px-3 py-2 text-xs font-bold uppercase tracking-widest text-zinc-500 hover:border-zinc-400 hover:text-zinc-800"
                            >
                                Close
                            </button>
                        </div>

                        <form onSubmit={saveProfile} className="mt-5 grid gap-4 md:grid-cols-2">
                            <label className="space-y-1.5 md:col-span-2">
                                <span className="flex items-center gap-2 text-[10px] font-extrabold uppercase tracking-[0.28em] text-zinc-400">
                                    <UserCircle2 className="h-3.5 w-3.5" />
                                    Display name
                                </span>
                                <input
                                    type="text"
                                    value={draftProfile.name}
                                    onChange={(e) => setDraftProfile((prev) => ({ ...prev, name: e.target.value }))}
                                    className="w-full rounded-2xl border border-zinc-200 bg-zinc-50 px-4 py-3 text-sm font-semibold text-zinc-950 outline-none transition-all focus:border-brand-violet focus:ring-2 focus:ring-brand-violet/20"
                                />
                            </label>

                            <label className="space-y-1.5 md:col-span-2">
                                <span className="flex items-center gap-2 text-[10px] font-extrabold uppercase tracking-[0.28em] text-zinc-400">
                                    <Mail className="h-3.5 w-3.5" />
                                    Email address
                                </span>
                                <input
                                    type="email"
                                    value={draftProfile.email}
                                    onChange={(e) => setDraftProfile((prev) => ({ ...prev, email: e.target.value }))}
                                    className="w-full rounded-2xl border border-zinc-200 bg-zinc-50 px-4 py-3 text-sm font-semibold text-zinc-950 outline-none transition-all focus:border-brand-violet focus:ring-2 focus:ring-brand-violet/20"
                                />
                            </label>

                            <label className="space-y-1.5">
                                <span className="flex items-center gap-2 text-[10px] font-extrabold uppercase tracking-[0.28em] text-zinc-400">
                                    <BriefcaseBusiness className="h-3.5 w-3.5" />
                                    Title
                                </span>
                                <input
                                    type="text"
                                    value={draftProfile.title}
                                    onChange={(e) => setDraftProfile((prev) => ({ ...prev, title: e.target.value }))}
                                    className="w-full rounded-2xl border border-zinc-200 bg-zinc-50 px-4 py-3 text-sm font-semibold text-zinc-950 outline-none transition-all focus:border-brand-violet focus:ring-2 focus:ring-brand-violet/20"
                                />
                            </label>

                            <label className="space-y-1.5">
                                <span className="text-[10px] font-extrabold uppercase tracking-[0.28em] text-zinc-400">
                                    Department
                                </span>
                                <input
                                    type="text"
                                    value={draftProfile.department}
                                    onChange={(e) => setDraftProfile((prev) => ({ ...prev, department: e.target.value }))}
                                    className="w-full rounded-2xl border border-zinc-200 bg-zinc-50 px-4 py-3 text-sm font-semibold text-zinc-950 outline-none transition-all focus:border-brand-violet focus:ring-2 focus:ring-brand-violet/20"
                                />
                            </label>

                            <div className="md:col-span-2 mt-2 flex flex-wrap items-center justify-between gap-3 rounded-2xl border border-zinc-200 bg-zinc-50 px-4 py-3">
                                <div className="text-xs text-zinc-500">
                                    <span className="block font-bold uppercase tracking-[0.28em] text-zinc-400">Saved locally</span>
                                    Profile changes remain in the frontend only.
                                </div>
                                <button
                                    type="submit"
                                    className="inline-flex items-center gap-2 rounded-full bg-brand-dark px-4 py-2.5 text-xs font-bold uppercase tracking-[0.28em] text-white transition-all hover:bg-brand-violet"
                                >
                                    <Save className="h-3.5 w-3.5" />
                                    Save profile
                                </button>
                            </div>
                        </form>
                    </div>
                </div>
            )}
        </div>
    );
}
