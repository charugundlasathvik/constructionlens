import React from 'react';
import { FolderKanban, Upload, Clock3, MapPin, Tag, Layers3 } from 'lucide-react';
import Card from '../components/Card';
import Badge from '../components/Badge';

const projects = [
    { name: 'Site B Hyperscale', discipline: 'Data Hall + MEP', phase: 'Execution', status: 'major', progress: 82 },
    { name: 'Substation Upgrade', discipline: 'Electrical', phase: 'Commissioning', status: 'compliant', progress: 91 },
    { name: 'Cooling Loop Expansion', discipline: 'Mechanical', phase: 'Procurement', status: 'reviewed', progress: 74 },
];

const workspaceCards = [
    { title: 'Workspace metadata', value: '24 records', note: 'Budget, site, and package information' },
    { title: 'Active uploads', value: '12 files', note: 'Specs, drawings, and RFIs queued' },
    { title: 'Open actions', value: '8 tasks', note: 'Awaiting approvals and clears' },
];

export default function ProjectsPortfolio() {
    return (
        <div className="space-y-8">
            <div className="flex flex-col gap-4 lg:flex-row lg:items-end lg:justify-between">
                <div>
                    <p className="text-[10px] font-bold uppercase tracking-[0.35em] text-zinc-400">Projects Portfolio</p>
                    <h1 className="mt-1 text-4xl font-black tracking-tight text-zinc-950 uppercase leading-none">Workspace Library</h1>
                    <p className="mt-2 max-w-2xl text-sm font-semibold text-zinc-500 font-mono">Manage project metadata, uploads, and workspace-level documents from one portfolio view.</p>
                </div>
                <button className="inline-flex items-center gap-2 rounded-full bg-brand-dark px-4 py-2.5 text-xs font-bold uppercase tracking-[0.3em] text-brand-lime">
                    <Upload className="h-3.5 w-3.5" />
                    New Upload
                </button>
            </div>

            <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-3">
                {workspaceCards.map((card) => (
                    <Card key={card.title} variant="light" className="p-5">
                        <div className="text-[10px] font-bold uppercase tracking-[0.35em] text-zinc-400">{card.title}</div>
                        <div className="mt-2 text-3xl font-black text-zinc-950">{card.value}</div>
                        <div className="mt-1 text-sm text-zinc-500">{card.note}</div>
                    </Card>
                ))}
            </div>

            <div className="grid gap-6 xl:grid-cols-[1.1fr_0.9fr]">
                <Card variant="light" className="p-6 space-y-4">
                    <div className="flex items-center justify-between">
                        <div>
                            <h2 className="text-lg font-black uppercase tracking-tight text-zinc-950">Project Spaces</h2>
                            <p className="text-xs font-mono font-semibold text-zinc-500">Execution, commissioning, and procurement scope</p>
                        </div>
                        <FolderKanban className="h-5 w-5 text-brand-violet" />
                    </div>
                    <div className="space-y-3">
                        {projects.map((project) => (
                            <div key={project.name} className="rounded-2xl border border-zinc-200 bg-white p-4 transition hover:border-brand-violet/40 hover:shadow-sm">
                                <div className="flex flex-col gap-3 sm:flex-row sm:items-start sm:justify-between">
                                    <div>
                                        <div className="text-lg font-black text-zinc-950">{project.name}</div>
                                        <div className="mt-1 flex flex-wrap gap-2 text-[10px] font-bold uppercase tracking-[0.28em] text-zinc-400">
                                            <span className="inline-flex items-center gap-1 rounded-full bg-zinc-100 px-2.5 py-1"><Tag className="h-3 w-3" />{project.discipline}</span>
                                            <span className="inline-flex items-center gap-1 rounded-full bg-zinc-100 px-2.5 py-1"><Layers3 className="h-3 w-3" />{project.phase}</span>
                                        </div>
                                    </div>
                                    <Badge state={project.status} />
                                </div>
                                <div className="mt-4 h-3 rounded-full bg-zinc-100 overflow-hidden">
                                    <div className="h-full rounded-full bg-brand-violet" style={{ width: `${project.progress}%` }} />
                                </div>
                            </div>
                        ))}
                    </div>
                </Card>

                <Card variant="dark" className="p-6 space-y-4">
                    <h2 className="text-lg font-black uppercase tracking-tight text-white">Portfolio Activity</h2>
                    <div className="space-y-3">
                        <div className="rounded-2xl border border-white/10 bg-white/5 p-4">
                            <div className="flex items-center gap-2 text-xs font-bold uppercase tracking-widest text-zinc-400"><Clock3 className="h-3.5 w-3.5 text-brand-lime" />Latest changes</div>
                            <p className="mt-2 text-sm text-zinc-300">Documents uploaded for Project B design pack and commissioning evidence set.</p>
                        </div>
                        <div className="rounded-2xl border border-white/10 bg-white/5 p-4">
                            <div className="flex items-center gap-2 text-xs font-bold uppercase tracking-widest text-zinc-400"><MapPin className="h-3.5 w-3.5 text-brand-lime" />Workspace scope</div>
                            <p className="mt-2 text-sm text-zinc-300">Projects are grouped by site, package, and discipline for fast navigation.</p>
                        </div>
                    </div>
                </Card>
            </div>
        </div>
    );
}
