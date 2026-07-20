import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { 
    MapPinned, 
    AlertTriangle, 
    ShieldCheck, 
    ShieldAlert,
    Map, 
    Anchor, 
    RefreshCw, 
    ChevronDown, 
    ChevronUp, 
    FileText, 
    X, 
    ChevronRight,
    Loader2
} from 'lucide-react';
import Card from '../components/Card';
import { supplyChainApi } from '../api/supplyChain';
import { useWorkspace } from '../context/WorkspaceContext';

export default function SupplyChainVisibility() {
    const { currentProject } = useWorkspace();
    const navigate = useNavigate();
    const [loading, setLoading] = useState(false);
    const [report, setReport] = useState(null);
    const [syncCount, setSyncCount] = useState(0);
    const [expandedShipments, setExpandedShipments] = useState({ 'SHP-UPS-01': true });
    const [expandedSuppliers, setExpandedSuppliers] = useState({ 'Vendor A': true });
    const [selectedDoc, setSelectedDoc] = useState(null);

    const procurementItems = [
        { item_id: 'ITEM-1', equipment_name: 'Hyperscale Switchgear Panel', category: 'Electrical', manufacturer: 'PowerSys Co', supplier: 'Vendor A', purchase_order: 'PO-902', required_date: '2026-07-25', expected_delivery: '2026-07-20', status: 'SHIPPING', linked_schedule_activity: 'ACT-3', order_date: '2026-04-01' },
        { item_id: 'ITEM-2', equipment_name: 'Centrifugal Cooling Towers', category: 'HVAC', manufacturer: 'ThermaFlow Corp', supplier: 'Vendor B', purchase_order: 'PO-908', required_date: '2026-08-10', expected_delivery: '2026-08-08', status: 'MANUFACTURING', linked_schedule_activity: 'ACT-4', order_date: '2026-05-01' },
    ];

    const activeSuppliers = [
        { supplier_id: 'SUP-A', company_name: 'Vendor A', country: 'Global', performance_score: 0.92, on_time_delivery_rate: 0.88, quality_score: 0.96, average_lead_time: 90 },
        { supplier_id: 'SUP-B', company_name: 'Vendor B', country: 'Europe', performance_score: 0.84, on_time_delivery_rate: 0.79, quality_score: 0.90, average_lead_time: 60 },
    ];

    const activeShipments = [
        { shipment_id: 'SHP-UPS-01', carrier: 'OceanFreight Inc', origin: 'Rotterdam Port', destination: 'Houston Port', current_location: 'Mid-Atlantic (29.76N, -95.36W)', estimated_arrival: '2026-07-20', transport_mode: 'SEA', customs_status: 'PENDING' },
    ];

    const runSupplyChainAnalysis = async (isSync = false) => {
        setLoading(true);
        try {
            const nextSync = isSync ? syncCount + 1 : syncCount;
            if (isSync) {
                setSyncCount(nextSync);
            }
            const data = await supplyChainApi.analyze(
                procurementItems,
                activeSuppliers,
                activeShipments,
                '2026-07-16',
                [],
                [],
                nextSync
            );
            setReport(data);
        } catch (err) {
            console.error('Supply chain analyze failed, using contextual fallback report', err);
            
            // Replicate deterministic sync progress states offline
            const nextSync = isSync ? syncCount + 1 : syncCount;
            const fallbackEta = nextSync === 0 ? '2026-07-20' : (nextSync === 1 ? '2026-07-26' : '2026-08-01');
            const fallbackDelay = nextSync === 0 ? 0 : (nextSync === 1 ? 6 : 12);
            const fallbackStage = nextSync === 0 ? 'In Transit' : (nextSync >= 3 ? 'Delivered' : 'Customs');
            const fallbackStatus = nextSync === 0 ? 'Transit' : (nextSync === 1 ? 'Customs Delay' : (nextSync === 2 ? 'Critical Port Hold' : 'Delivered'));
            const fallbackRisk = nextSync === 0 ? 'LOW' : (nextSync === 1 ? 'MEDIUM' : (nextSync === 2 ? 'HIGH' : 'LOW'));
            const fallbackLocation = nextSync === 0 ? 'Mid-Atlantic (29.76N, -95.36W)' : (nextSync === 1 ? 'Houston Port Customs' : (nextSync === 2 ? 'Houston Port Impound' : 'Houston Hyperscale DC-01 Site'));
            const fallbackSummary = nextSync === 0 
                ? 'Shipment is on schedule. No immediate impact on project activities.' 
                : (nextSync === 1 ? 'Shipment is delayed by 6 days. Electrical installation may be affected.' : (nextSync === 2 ? 'Shipment delay of 12 days is likely to affect the critical path. Immediate intervention is recommended.' : 'Shipment has been delivered. Installation is underway.'));

            setReport({
                summary: 'Supply Chain Audit completed.',
                executive_summary: nextSync === 0 
                    ? 'All logistics channels are operating normally. Expected site buffer limits are safe.'
                    : `Disruptions detected in PO-902 switchgear delivery with a delay of ${fallbackDelay} days.`,
                supplier_rankings: { 'Vendor A': 0.92, 'Vendor B': 0.84 },
                shipment_status: { carrier: 'OceanFreight Inc', eta: fallbackEta, status: fallbackStatus },
                recommended_actions: nextSync === 0 
                    ? ['Maintain current logistics monitoring schedule.'] 
                    : ['Initiate emergency alternate switchgear supply check.', 'Reschedule installation start task.'],
                shipments: [
                    {
                        shipment_id: 'SHP-UPS-01',
                        equipment: 'Hyperscale Switchgear Panel',
                        supplier: 'Vendor A',
                        status: fallbackStatus,
                        origin: 'Rotterdam Port',
                        current_location: fallbackLocation,
                        destination: 'Houston Port',
                        eta: fallbackEta,
                        delay_days: fallbackDelay,
                        timeline_stage: fallbackStage,
                        risk_level: fallbackRisk,
                        affected_activities: ['Main Switchgear Installation', 'Electrical Testing'],
                        ai_summary: fallbackSummary,
                        related_documents: ['UPS Vendor Submittal.pdf', 'Electrical Specification.pdf', 'Purchase Order.pdf', 'FAT Report.pdf']
                    }
                ],
                suppliers: [
                    {
                        supplier_name: 'Vendor A',
                        qa_pass_rate: 0.96,
                        delivery_performance: 0.88,
                        average_delay_days: 5,
                        documents_submitted: 14,
                        open_ncr_count: 0,
                        overall_risk: 'LOW'
                    },
                    {
                        supplier_name: 'Vendor B',
                        qa_pass_rate: 0.90,
                        delivery_performance: 0.79,
                        average_delay_days: 12,
                        documents_submitted: 8,
                        open_ncr_count: 2,
                        overall_risk: 'MEDIUM'
                    }
                ]
            });
        } finally {
            setLoading(false);
        }
    };

    useEffect(() => {
        runSupplyChainAnalysis();
    }, [currentProject.id]);

    const toggleShipment = (id) => {
        setExpandedShipments(prev => ({
            ...prev,
            [id]: !prev[id]
        }));
    };

    const toggleSupplier = (name) => {
        setExpandedSuppliers(prev => ({
            ...prev,
            [name]: !prev[name]
        }));
    };

    const askCopilot = (shp) => {
        let promptText = `Summarize all project documents related to Shipment ${shp.shipment_id}.`;
        if (shp.delay_days > 0) {
            promptText = `What risks are associated with Shipment ${shp.shipment_id} and its delay of ${shp.delay_days} days?`;
        }
        navigate(`/knowledge-copilot?query=${encodeURIComponent(promptText)}`);
    };

    const viewRelatedDocs = () => {
        navigate('/documents-repository');
    };

    const openDocPreview = (docName, shp) => {
        setSelectedDoc({
            name: docName,
            size: docName.includes('Submittal') ? '4.8 MB' : (docName.includes('Specification') ? '12.4 MB' : '1.2 MB'),
            type: 'PDF Document',
            createdDate: '2026-07-16',
            path: `/workspace/${currentProject.id}/logistics/${shp.shipment_id}/${docName}`
        });
    };

    return (
        <div className="space-y-8">
            <div className="flex flex-col gap-4 sm:flex-row sm:items-end sm:justify-between">
                <div>
                    <p className="text-[10px] font-bold uppercase tracking-[0.35em] text-zinc-400">Supply Chain Visibility</p>
                    <h1 className="mt-1 text-4xl font-black tracking-tight text-zinc-950 uppercase leading-none">Procurement Intelligence</h1>
                    <p className="mt-2 max-w-2xl text-sm font-semibold text-zinc-500 font-mono">
                        Workspace: <strong className="text-brand-violet">{currentProject.name}</strong>
                    </p>
                </div>
                <button
                    onClick={() => runSupplyChainAnalysis(true)}
                    disabled={loading}
                    className="inline-flex items-center gap-2 rounded-full border border-zinc-200 bg-white px-3.5 py-2 text-xs font-bold text-zinc-600 hover:border-brand-violet hover:text-brand-violet disabled:opacity-50 transition-all"
                >
                    {loading ? (
                        <Loader2 className="h-3.5 w-3.5 animate-spin" />
                    ) : (
                        <RefreshCw className="h-3.5 w-3.5" />
                    )}
                    Sync Shipments
                </button>
            </div>

            <div className="grid gap-6 xl:grid-cols-[1.1fr_0.9fr]">
                <Card variant="light" className="p-6 space-y-6">
                    <div className="flex items-center justify-between">
                        <div>
                            <h2 className="text-lg font-black uppercase tracking-tight text-zinc-950">Vessel Transit Monitor</h2>
                            <p className="text-xs font-mono font-semibold text-zinc-500">Live logistics coordinates and carriers</p>
                        </div>
                        <MapPinned className="h-5 w-5 text-brand-violet" />
                    </div>

                    <div className="space-y-4">
                        {report && report.shipments ? report.shipments.map((shp) => {
                            const isExpanded = !!expandedShipments[shp.shipment_id];
                            return (
                                <div key={shp.shipment_id} className="rounded-2xl border border-zinc-200 bg-white p-4 space-y-4 transition-all">
                                    <div 
                                        onClick={() => toggleShipment(shp.shipment_id)}
                                        className="flex items-start justify-between cursor-pointer group"
                                    >
                                        <div>
                                            <div className="text-[10px] font-mono font-bold text-zinc-400">Tracking: {shp.shipment_id}</div>
                                            <div className="text-base font-black text-zinc-950 group-hover:text-brand-violet transition-colors">
                                                {shp.equipment}
                                            </div>
                                            <div className="text-xs font-mono font-semibold text-zinc-500">{shp.supplier}</div>
                                        </div>
                                        <div className="flex items-center gap-2">
                                            <span className={`rounded-full border px-2.5 py-1 text-[9px] font-black uppercase tracking-wider ${
                                                shp.risk_level === 'HIGH' ? 'bg-rose-50 border-rose-200 text-rose-700' :
                                                shp.risk_level === 'MEDIUM' ? 'bg-amber-50 border-amber-200 text-amber-700' :
                                                'bg-emerald-50 border-emerald-200 text-emerald-700'
                                            }`}>
                                                {shp.risk_level} RISK
                                            </span>
                                            {isExpanded ? <ChevronUp className="h-4 w-4 text-zinc-400" /> : <ChevronDown className="h-4 w-4 text-zinc-400" />}
                                        </div>
                                    </div>

                                    {isExpanded && (
                                        <div className="pt-4 border-t border-zinc-100 space-y-6 text-xs text-zinc-600">
                                            {/* Section 1: Shipment Information */}
                                            <div className="space-y-3">
                                                <h3 className="text-xs font-black uppercase tracking-wider text-zinc-400 font-mono">Shipment Information</h3>
                                                <div className="grid gap-3 sm:grid-cols-2 md:grid-cols-3 font-semibold text-zinc-800">
                                                    <div><span className="text-zinc-400 uppercase font-mono text-[9px]">Origin:</span> <br/>{shp.origin}</div>
                                                    <div><span className="text-zinc-400 uppercase font-mono text-[9px]">Destination:</span> <br/>{shp.destination}</div>
                                                    <div><span className="text-zinc-400 uppercase font-mono text-[9px]">Location:</span> <br/>{shp.current_location}</div>
                                                    <div><span className="text-zinc-400 uppercase font-mono text-[9px]">Status:</span> <br/>{shp.status}</div>
                                                    <div><span className="text-zinc-400 uppercase font-mono text-[9px]">ETA:</span> <br/>{shp.eta}</div>
                                                    <div><span className="text-zinc-400 uppercase font-mono text-[9px]">Delay:</span> <br/>{shp.delay_days} days</div>
                                                </div>

                                                <div className="mt-4">
                                                    <span className="text-zinc-400 uppercase font-mono text-[9px] font-bold">Transit Status Timeline</span>
                                                    <div className="mt-2 flex flex-wrap items-center gap-1.5 font-mono text-[10px] font-bold">
                                                        {['Ordered', 'Manufactured', 'In Transit', 'Customs', 'Delivered'].map((stage, idx) => {
                                                            const isCurrent = shp.timeline_stage === stage;
                                                            return (
                                                                <React.Fragment key={stage}>
                                                                    <span className={`px-2 py-1 rounded-md border ${
                                                                        isCurrent 
                                                                            ? 'bg-brand-violet text-white border-brand-violet shadow-sm' 
                                                                            : 'bg-zinc-50 text-zinc-400 border-zinc-200'
                                                                    }`}>
                                                                        {stage}
                                                                    </span>
                                                                    {idx < 4 && <ChevronRight className="h-3 w-3 text-zinc-300" />}
                                                                </React.Fragment>
                                                            );
                                                        })}
                                                    </div>
                                                </div>
                                            </div>

                                            {/* Section 2: Project Impact */}
                                            <div className="space-y-2">
                                                <h3 className="text-xs font-black uppercase tracking-wider text-zinc-400 font-mono">Project Impact</h3>
                                                <div className="flex flex-wrap gap-2">
                                                    {shp.affected_activities.map((act, i) => (
                                                        <span key={i} className="inline-flex items-center gap-1.5 rounded-full bg-zinc-100 px-3 py-1 font-mono text-[10px] font-bold text-zinc-600 border border-zinc-200">
                                                            <span className="h-1.5 w-1.5 rounded-full bg-zinc-400 animate-pulse" />
                                                            {act}
                                                        </span>
                                                    ))}
                                                </div>
                                            </div>

                                            {/* Section 3: Related Documents */}
                                            <div className="space-y-2">
                                                <h3 className="text-xs font-black uppercase tracking-wider text-zinc-400 font-mono">Related Documents</h3>
                                                <div className="grid gap-2 sm:grid-cols-2">
                                                    {shp.related_documents.map((doc, i) => (
                                                        <button
                                                            key={i}
                                                            onClick={() => openDocPreview(doc, shp)}
                                                            className="flex items-center gap-2 rounded-xl border border-zinc-200 bg-zinc-50 p-2.5 text-left text-xs font-bold text-zinc-700 hover:border-brand-violet hover:bg-brand-violet/5 hover:text-brand-violet transition-all"
                                                        >
                                                            <FileText className="h-4 w-4 text-zinc-400 shrink-0" />
                                                            <span className="truncate">{doc}</span>
                                                        </button>
                                                    ))}
                                                </div>
                                            </div>

                                            {/* Section 4: AI Shipment Summary */}
                                            <div className="space-y-2">
                                                <h3 className="text-xs font-black uppercase tracking-wider text-zinc-400 font-mono">AI Shipment Summary</h3>
                                                <div className={`rounded-2xl border p-4 flex gap-3 ${
                                                    shp.risk_level === 'HIGH' ? 'bg-rose-50/50 border-rose-100' :
                                                    shp.risk_level === 'MEDIUM' ? 'bg-amber-50/50 border-amber-100' :
                                                    'bg-emerald-50/50 border-emerald-100'
                                                }`}>
                                                    <div className="mt-0.5">
                                                        {shp.risk_level === 'HIGH' ? <ShieldAlert className="h-5 w-5 text-rose-500" /> :
                                                         shp.risk_level === 'MEDIUM' ? <AlertTriangle className="h-5 w-5 text-amber-500" /> :
                                                         <ShieldCheck className="h-5 w-5 text-emerald-500" />}
                                                    </div>
                                                    <div className="space-y-1">
                                                        <div className="flex items-center gap-1.5">
                                                            <span className={`h-1.5 w-1.5 rounded-full ${
                                                                shp.risk_level === 'HIGH' ? 'bg-rose-500 animate-pulse' :
                                                                shp.risk_level === 'MEDIUM' ? 'bg-amber-500 animate-pulse' :
                                                                'bg-emerald-500'
                                                            }`} />
                                                            <span className="text-[10px] font-bold uppercase tracking-wider font-mono text-zinc-500">
                                                                Status: {
                                                                    shp.risk_level === 'HIGH' ? 'Critical' :
                                                                    shp.risk_level === 'MEDIUM' ? 'Attention' :
                                                                    'Normal'
                                                                }
                                                            </span>
                                                        </div>
                                                        <p className="font-mono text-xs font-bold text-zinc-700 leading-relaxed">
                                                            {shp.ai_summary}
                                                        </p>
                                                    </div>
                                                </div>
                                            </div>

                                            {/* Section 5: Quick Actions */}
                                            <div className="pt-2 border-t border-zinc-100 space-y-2">
                                                <h3 className="text-xs font-black uppercase tracking-wider text-zinc-400 font-mono">Quick Actions</h3>
                                                <div className="flex flex-wrap gap-2.5">
                                                    <button
                                                        onClick={() => askCopilot(shp)}
                                                        className="inline-flex items-center gap-2 rounded-full bg-zinc-900 px-4 py-2.5 text-xs font-bold uppercase tracking-wider text-brand-lime hover:bg-zinc-800 transition-colors"
                                                    >
                                                        <RefreshCw className="h-3.5 w-3.5 animate-spin-slow text-brand-lime/75" />
                                                        Ask Knowledge Copilot
                                                    </button>
                                                    <button
                                                        onClick={viewRelatedDocs}
                                                        className="inline-flex items-center gap-2 rounded-full border border-zinc-200 bg-white px-4 py-2.5 text-xs font-bold uppercase tracking-wider text-zinc-700 hover:border-zinc-300 hover:text-zinc-900 transition-all"
                                                    >
                                                        <FileText className="h-3.5 w-3.5 text-zinc-400" />
                                                        View Related Documents
                                                    </button>
                                                </div>
                                            </div>
                                        </div>
                                    )}
                                </div>
                            );
                        }) : (
                            <div className="text-center text-xs font-bold text-zinc-400 py-12 font-mono">
                                Loading logistics monitoring database...
                            </div>
                        )}
                    </div>
                </Card>

                <Card variant="light" className="p-6 space-y-6">
                    <div className="flex items-center justify-between">
                        <div>
                            <h2 className="text-lg font-black uppercase tracking-tight text-zinc-950">AI Supplier Performance</h2>
                            <p className="text-xs font-mono font-semibold text-zinc-500">Performance ratings and quality metrics</p>
                        </div>
                    </div>

                    {loading ? (
                        <div className="space-y-3 animate-pulse">
                            <div className="h-24 bg-zinc-100 rounded-2xl"></div>
                            <div className="h-24 bg-zinc-100 rounded-2xl"></div>
                        </div>
                    ) : !report ? (
                        <div className="text-center text-sm font-semibold text-zinc-400 p-8 font-mono">
                            Loading supply chain metrics...
                        </div>
                    ) : (
                        <div className="space-y-4">
                            <div className="rounded-2xl bg-zinc-900 p-4 text-white">
                                <div className="text-[10px] font-bold uppercase tracking-widest text-zinc-400 font-mono">Logistics Risk Summary</div>
                                <p className="mt-2 text-xs text-zinc-300 font-mono leading-relaxed">{report.executive_summary}</p>
                            </div>

                            <div className="space-y-3">
                                {report.suppliers ? report.suppliers.map((sup) => {
                                    const isExpanded = !!expandedSuppliers[sup.supplier_name];
                                    return (
                                        <div key={sup.supplier_name} className="rounded-2xl border border-zinc-200 bg-white p-4 transition-all">
                                            <div 
                                                onClick={() => toggleSupplier(sup.supplier_name)}
                                                className="flex items-center justify-between cursor-pointer group"
                                            >
                                                <div className="text-sm font-bold text-zinc-950 group-hover:text-brand-violet transition-colors">
                                                    {sup.supplier_name}
                                                </div>
                                                <div className="flex items-center gap-2">
                                                    <span className={`rounded-full px-2.5 py-0.5 text-[9px] font-black uppercase tracking-wider border ${
                                                        sup.overall_risk === 'HIGH' ? 'bg-rose-50 border-rose-200 text-rose-700' :
                                                        sup.overall_risk === 'MEDIUM' ? 'bg-amber-50 border-amber-200 text-amber-700' :
                                                        'bg-emerald-50 border-emerald-200 text-emerald-700'
                                                    }`}>
                                                        {sup.overall_risk} RISK
                                                    </span>
                                                    {isExpanded ? <ChevronUp className="h-4 w-4 text-zinc-400" /> : <ChevronDown className="h-4 w-4 text-zinc-400" />}
                                                </div>
                                            </div>

                                            {isExpanded && (
                                                <div className="mt-4 pt-4 border-t border-zinc-100 grid grid-cols-2 gap-4 text-xs font-semibold text-zinc-600">
                                                    <div className="space-y-0.5">
                                                        <span className="text-[10px] font-bold uppercase tracking-wider text-zinc-400 font-mono">QA Pass Rate</span>
                                                        <div className="text-zinc-800 text-sm font-black">{(sup.qa_pass_rate * 100).toFixed(0)}%</div>
                                                    </div>
                                                    <div className="space-y-0.5">
                                                        <span className="text-[10px] font-bold uppercase tracking-wider text-zinc-400 font-mono">Delivery Performance</span>
                                                        <div className="text-zinc-800 text-sm font-black">{(sup.delivery_performance * 100).toFixed(0)}%</div>
                                                    </div>
                                                    <div className="space-y-0.5">
                                                        <span className="text-[10px] font-bold uppercase tracking-wider text-zinc-400 font-mono">Average Delay</span>
                                                        <div className="text-zinc-800 text-sm font-black">{sup.average_delay_days} Days</div>
                                                    </div>
                                                    <div className="space-y-0.5">
                                                        <span className="text-[10px] font-bold uppercase tracking-wider text-zinc-400 font-mono">Documents Submitted</span>
                                                        <div className="text-zinc-800 text-sm font-black">{sup.documents_submitted} Documents</div>
                                                    </div>
                                                    <div className="space-y-0.5">
                                                        <span className="text-[10px] font-bold uppercase tracking-wider text-zinc-400 font-mono">Open NCRs</span>
                                                        <div className={`text-sm font-black ${sup.open_ncr_count > 0 ? 'text-rose-600' : 'text-zinc-800'}`}>
                                                            {sup.open_ncr_count} Reports
                                                        </div>
                                                    </div>
                                                    <div className="space-y-0.5">
                                                        <span className="text-[10px] font-bold uppercase tracking-wider text-zinc-400 font-mono">Overall Risk</span>
                                                        <div className={`text-sm font-black ${
                                                            sup.overall_risk === 'HIGH' ? 'text-rose-600' :
                                                            sup.overall_risk === 'MEDIUM' ? 'text-amber-600' :
                                                            'text-emerald-600'
                                                        }`}>
                                                            {sup.overall_risk}
                                                        </div>
                                                    </div>
                                                </div>
                                            )}
                                        </div>
                                    );
                                }) : null}
                            </div>
                        </div>
                    )}
                </Card>
            </div>

            {/* Document Metadata Drawer/Modal */}
            {selectedDoc && (
                <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/60 backdrop-blur-sm p-4">
                    <div className="w-full max-w-md rounded-[2rem] border border-zinc-200 bg-white p-6 shadow-xl space-y-4">
                        <div className="flex items-center justify-between border-b border-zinc-100 pb-3">
                            <div className="flex items-center gap-2">
                                <FileText className="h-5 w-5 text-brand-violet" />
                                <h3 className="text-sm font-black uppercase tracking-wider text-zinc-950">Document Metadata</h3>
                            </div>
                            <button 
                                onClick={() => setSelectedDoc(null)}
                                className="rounded-full p-1.5 text-zinc-400 hover:bg-zinc-100 hover:text-zinc-600 transition-colors"
                            >
                                <X className="h-4 w-4" />
                            </button>
                        </div>
                        
                        <div className="space-y-3 text-xs font-semibold text-zinc-600">
                            <div>
                                <span className="text-[10px] font-bold uppercase tracking-wider text-zinc-400 font-mono">File Name</span>
                                <p className="text-sm font-bold text-zinc-900">{selectedDoc.name}</p>
                            </div>
                            <div className="grid grid-cols-2 gap-3">
                                <div>
                                    <span className="text-[10px] font-bold uppercase tracking-wider text-zinc-400 font-mono">File Size</span>
                                    <p className="text-zinc-900">{selectedDoc.size}</p>
                                </div>
                                <div>
                                    <span className="text-[10px] font-bold uppercase tracking-wider text-zinc-400 font-mono">Status</span>
                                    <p className="text-emerald-600 flex items-center gap-1 font-bold">
                                        <span className="h-1.5 w-1.5 rounded-full bg-emerald-500" />
                                        Indexed
                                    </p>
                                </div>
                                <div>
                                    <span className="text-[10px] font-bold uppercase tracking-wider text-zinc-400 font-mono">Type</span>
                                    <p className="text-zinc-900">{selectedDoc.type}</p>
                                </div>
                                <div>
                                    <span className="text-[10px] font-bold uppercase tracking-wider text-zinc-400 font-mono">Created Date</span>
                                    <p className="text-zinc-900">{selectedDoc.createdDate}</p>
                                </div>
                            </div>
                            <div>
                                <span className="text-[10px] font-bold uppercase tracking-wider text-zinc-400 font-mono">Storage Path</span>
                                <p className="font-mono text-[10px] text-zinc-500 truncate">{selectedDoc.path}</p>
                            </div>
                        </div>

                        <div className="pt-3 border-t border-zinc-100 flex gap-2 justify-end">
                            <button
                                onClick={() => {
                                    setSelectedDoc(null);
                                    navigate('/documents-repository');
                                }}
                                className="rounded-full bg-zinc-900 px-4 py-2.5 text-xs font-bold uppercase tracking-wider text-brand-lime hover:bg-zinc-800 transition-colors"
                            >
                                Go to Document Repository
                            </button>
                            <button
                                onClick={() => setSelectedDoc(null)}
                                className="rounded-full border border-zinc-200 bg-white px-4 py-2.5 text-xs font-bold uppercase tracking-wider text-zinc-600 hover:bg-zinc-50 hover:text-zinc-900 transition-colors"
                            >
                                Close
                            </button>
                        </div>
                    </div>
                </div>
            )}
        </div>
    );
}
