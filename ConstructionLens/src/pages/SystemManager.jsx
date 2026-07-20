import React, { useState } from 'react';
import {
    Upload,
    FileText,
    Check,
    AlertTriangle,
    RefreshCw,
    Cpu,
    Clock,
    ShieldCheck,
    Loader2
} from 'lucide-react';
import Card from '../components/Card';
import Toggle from '../components/Toggle';
import { useUser } from '../context/UserContext';
import { vendorEquipmentData, systemPerformanceStats } from '../data/mockData';

export default function SystemManager() {
    const { role } = useUser();
    const [equipmentList, setEquipmentList] = useState(vendorEquipmentData);
    const [uploadState, setUploadState] = useState('idle'); // idle, uploading, analyzed, error
    const [droppedFile, setDroppedFile] = useState(null);

    const toggleArrival = (id, newChecked) => {
        setEquipmentList(prev =>
            prev.map(item => {
                if (item.id === id) {
                    return {
                        ...item,
                        arrivedToday: newChecked,
                        status: newChecked ? 'Arrived' : 'Pending Delivery'
                    };
                }
                return item;
            })
        );
    };

    const simulateUpload = (fileName) => {
        setDroppedFile(fileName);
        setUploadState('uploading');

        // Simulate analyzing time
        setTimeout(() => {
            setUploadState('analyzed');

            // Auto add simulated item to table
            const newItem = {
                id: `VND-${Math.floor(1000 + Math.random() * 9000)}`,
                vendor: "Vertiv Co.",
                equipmentType: "Cooling Tower/CRAC",
                serialNo: `CRAC-LV-${Math.floor(1000 + Math.random() * 9000)}`,
                status: "Arrived",
                arrivedToday: true
            };

            setEquipmentList(prev => [newItem, ...prev]);
        }, 2000);
    };

    const handleDragOver = (e) => {
        e.preventDefault();
    };

    const handleDrop = (e) => {
        e.preventDefault();
        const files = e.dataTransfer.files;
        if (files.length > 0) {
            simulateUpload(files[0].name);
        }
    };

    const handleFileInput = (e) => {
        const files = e.target.files;
        if (files.length > 0) {
            simulateUpload(files[0].name);
        }
    };

    const resetUpload = () => {
        setUploadState('idle');
        setDroppedFile(null);
    };

    if (role && role !== 'SYSTEM MANAGER') {
        return (
            <div className="max-w-2xl space-y-4">
                <h1 className="text-4xl font-extrabold text-zinc-950 tracking-tight uppercase leading-none">
                    SYSTEM INTEGRATION DESK
                </h1>
                <Card variant="light" className="p-6 border border-amber-200 bg-amber-50/70">
                    <p className="text-sm font-bold text-amber-800 uppercase tracking-wider">Workspace locked</p>
                    <p className="mt-2 text-sm text-amber-700">
                        This page is reserved for the System Manager workspace. Switch roles from the login screen to view this dashboard.
                    </p>
                </Card>
            </div>
        );
    }

    return (
        <div className="space-y-8">
            {/* Page Header (Bold black headline + light gray subtitle) */}
            <div>
                <h1 className="text-4xl font-extrabold text-zinc-950 tracking-tight uppercase leading-none">
                    SYSTEM INTEGRATION DESK
                </h1>
                <p className="text-zinc-550 text-sm font-semibold mt-2.5 max-w-2xl font-mono">
                    Upload specifications or vendor submittals, inspect serial numbers and verify delivery configurations.
                </p>
                <p className="mt-2 text-[10px] uppercase font-bold tracking-[0.28em] text-brand-violet">
                    Active workspace: System Manager
                </p>
            </div>

            <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">

                {/* Left Side: Upload & Equipment Database */}
                <div className="lg:col-span-2 space-y-6">

                    {/* Upload Drag & Drop Zone */}
                    <Card variant="light" className="p-6">
                        <h2 className="text-lg font-black text-zinc-950 uppercase tracking-tight mb-4">
                            Upload Spec / Submittal
                        </h2>

                        <div
                            onDragOver={handleDragOver}
                            onDrop={handleDrop}
                            className="border-2 border-dashed border-zinc-200 hover:border-brand-violet rounded-2xl p-8 flex flex-col justify-center items-center text-center transition-colors duration-200 cursor-pointer bg-zinc-50/50"
                        >
                            <input
                                type="file"
                                id="file-input"
                                className="hidden"
                                accept=".pdf,.dwg,.csv"
                                onChange={handleFileInput}
                            />

                            {uploadState === 'idle' && (
                                <label htmlFor="file-input" className="cursor-pointer space-y-4">
                                    <div className="mx-auto h-12 w-12 rounded-full bg-zinc-100 flex items-center justify-center text-zinc-540">
                                        <Upload className="h-6 w-6" />
                                    </div>
                                    <div>
                                        <p className="text-sm font-extrabold text-zinc-900">
                                            Drag new submittal here, or <span className="text-brand-violet hover:underline">browse files</span>
                                        </p>
                                        <p className="text-xs text-zinc-400 font-medium mt-1 font-mono">
                                            Acceptable format standards: PDF, DWG, or CSV configuration lists.
                                        </p>
                                    </div>

                                    {/* File type pills */}
                                    <div className="flex gap-2 justify-center pt-2">
                                        <span className="px-2.5 py-0.5 rounded-full border border-zinc-200 text-[10px] font-mono font-bold text-zinc-500 uppercase tracking-wider bg-white">
                                            .pdf
                                        </span>
                                        <span className="px-2.5 py-0.5 rounded-full border border-zinc-200 text-[10px] font-mono font-bold text-zinc-500 uppercase tracking-wider bg-white">
                                            .dwg
                                        </span>
                                        <span className="px-2.5 py-0.5 rounded-full border border-zinc-200 text-[10px] font-mono font-bold text-zinc-500 uppercase tracking-wider bg-white">
                                            .csv
                                        </span>
                                    </div>
                                </label>
                            )}

                            {uploadState === 'uploading' && (
                                <div className="space-y-4 py-4">
                                    <Loader2 className="mx-auto h-10 w-10 text-brand-violet animate-spin" />
                                    <div>
                                        <p className="text-sm font-bold text-zinc-900 font-mono">Analyzing file: {droppedFile}</p>
                                        <p className="text-xs text-zinc-500 mt-1">Lens AI is crawling document tokens for matching specs...</p>
                                    </div>
                                </div>
                            )}

                            {uploadState === 'analyzed' && (
                                <div className="space-y-4 py-2">
                                    <div className="mx-auto h-12 w-12 rounded-full bg-emerald-100 text-emerald-600 flex items-center justify-center">
                                        <Check className="h-6 w-6" />
                                    </div>
                                    <div>
                                        <h4 className="text-sm font-black text-emerald-600 uppercase tracking-wider">Analysis Complete</h4>
                                        <p className="text-xs text-zinc-500 mt-1 font-mono">
                                            Stored & verified <strong>{droppedFile}</strong>. Added to equipment ledger.
                                        </p>
                                    </div>
                                    <button
                                        onClick={resetUpload}
                                        className="px-4 py-1.5 bg-brand-dark text-white rounded-full text-xs font-bold font-mono tracking-wider hover:bg-zinc-800"
                                    >
                                        UPLOAD ANOTHER WORKSPACE FILE
                                    </button>
                                </div>
                            )}
                        </div>
                    </Card>

                    {/* Vendor & Equipment Table */}
                    <Card variant="light" className="p-6">
                        <div>
                            <h2 className="text-lg font-black text-zinc-950 uppercase tracking-tight">Vendor & Equipment Catalog</h2>
                            <p className="text-xs text-zinc-500 font-semibold font-mono mt-0.5 mb-6">Verify arriving inventory, serial validation and dispatch statuses</p>
                        </div>

                        <div className="overflow-x-auto">
                            <table className="w-full text-left border-collapse">
                                <thead>
                                    <tr className="border-b border-zinc-150 text-[10px] uppercase font-bold text-zinc-400 font-mono tracking-wider">
                                        <th className="pb-3 text-left">Vendor ID</th>
                                        <th className="pb-3 px-4">Equipment Type</th>
                                        <th className="pb-3 px-4">Serial Number</th>
                                        <th className="pb-3 px-4">System Status</th>
                                        <th className="pb-3 text-right">Arrived Today?</th>
                                    </tr>
                                </thead>
                                <tbody className="divide-y divide-zinc-100 text-xs font-medium text-zinc-900">
                                    {equipmentList.map((eq) => (
                                        <tr key={eq.id} className="hover:bg-zinc-50/50 transition-colors">
                                            <td className="py-4 text-left font-mono font-bold text-zinc-950">
                                                {eq.id} <span className="text-[10px] text-zinc-400 font-normal">({eq.vendor})</span>
                                            </td>
                                            <td className="py-4 px-4 font-semibold text-zinc-800">
                                                {eq.equipmentType}
                                            </td>
                                            <td className="py-4 px-4 font-mono text-zinc-500">
                                                {eq.serialNo}
                                            </td>
                                            <td className="py-4 px-4">
                                                <span className={`px-2.5 py-0.5 rounded-full text-[10px] font-bold font-mono ${eq.status === 'Arrived'
                                                        ? 'bg-emerald-500/10 text-emerald-600 border border-emerald-500/20'
                                                        : eq.status.includes('Review')
                                                            ? 'bg-brand-violet/10 text-brand-violet border border-brand-violet/20'
                                                            : 'bg-zinc-100 text-zinc-500 border border-zinc-200'
                                                    }`}>
                                                    {eq.status}
                                                </span>
                                            </td>
                                            <td className="py-4 text-right">
                                                <Toggle
                                                    type="switch"
                                                    checked={eq.arrivedToday}
                                                    onChange={(checked) => toggleArrival(eq.id, checked)}
                                                />
                                            </td>
                                        </tr>
                                    ))}
                                </tbody>
                            </table>
                        </div>
                    </Card>

                </div>

                {/* Right Side: Status Panel (Contains the black card with lime metrics) */}
                <div className="space-y-6">

                    {/* Black KPI Summary Card with Lime Accent Numbers */}
                    <Card variant="dark" className="p-6 relative overflow-hidden">
                        <div className="absolute top-0 left-0 right-0 h-1 bg-brand-lime"></div>

                        <div className="space-y-6">
                            <div className="flex justify-between items-center">
                                <span className="text-[10px] font-bold tracking-widest font-mono text-zinc-450 uppercase">
                                    SYSTEM SUMMARY METRIC
                                </span>
                                <ShieldCheck className="h-4.5 w-4.5 text-brand-lime" />
                            </div>

                            <div>
                                <p className="text-zinc-450 text-xs font-semibold uppercase tracking-wider">Site Safety Rating</p>
                                <div className="flex items-baseline gap-2 mt-1">
                                    <h3 className="text-5xl font-black text-brand-lime tracking-tight">
                                        {systemPerformanceStats.safetyRating}
                                    </h3>
                                    <span className="text-[10px] text-emerald-500 font-mono font-bold uppercase">N+1 RATED</span>
                                </div>
                            </div>

                            <div className="border-t border-zinc-800 pt-4 space-y-3">
                                <div className="flex justify-between text-xs">
                                    <span className="text-zinc-400">Total Analyzed Specs</span>
                                    <span className="font-bold text-white font-mono">148 Manuals</span>
                                </div>
                                <div className="flex justify-between text-xs">
                                    <span className="text-zinc-400">Auto Verification Rate</span>
                                    <span className="font-bold text-white font-mono">99.2%</span>
                                </div>
                                <div className="flex justify-between text-xs">
                                    <span className="text-zinc-400">Active Sensors Online</span>
                                    <span className="font-bold text-brand-lime font-mono">412 Units</span>
                                </div>
                            </div>
                        </div>
                    </Card>

                    {/* Pending Alerts Panel */}
                    <Card variant="light" className="p-6">
                        <div className="flex justify-between items-center mb-6">
                            <div>
                                <h2 className="text-base font-black text-zinc-950 uppercase tracking-tight">System Alerts</h2>
                                <p className="text-xs text-zinc-400 font-mono mt-0.5">Critical calibration alerts</p>
                            </div>
                            <Clock className="h-4 w-4 text-brand-violet" />
                        </div>

                        <div className="space-y-4">
                            {systemPerformanceStats.pendingAlerts.map((alert) => (
                                <div
                                    key={alert.id}
                                    className={`p-3 rounded-xl border flex gap-3 ${alert.type === 'error'
                                            ? 'bg-red-500/5 border-red-200 text-red-700'
                                            : alert.type === 'warning'
                                                ? 'bg-amber-500/5 border-amber-250 text-amber-700'
                                                : 'bg-zinc-50 border-zinc-150 text-zinc-700'
                                        }`}
                                >
                                    <AlertTriangle className={`h-4.5 w-4.5 shrink-0 mt-0.5 ${alert.type === 'error' ? 'text-red-500' : alert.type === 'warning' ? 'text-amber-500' : 'text-zinc-450'
                                        }`} />
                                    <div className="text-xs">
                                        <p className="font-mono font-bold leading-normal">{alert.msg}</p>
                                        <p className="text-[10px] text-zinc-500 mt-1 uppercase font-bold tracking-wider font-mono">ACTION REQUIRED IMMEDIATELY</p>
                                    </div>
                                </div>
                            ))}
                        </div>
                    </Card>

                </div>

            </div>
        </div>
    );
}
