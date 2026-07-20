import React, { useState, useEffect } from 'react';
import { Radar, Play, AlertTriangle, CheckCircle, Clock, Sliders, RefreshCw } from 'lucide-react';
import Card from '../components/Card';
import KPIStat from '../components/KPIStat';
import { scheduleApi } from '../api/schedule';
import { useWorkspace } from '../context/WorkspaceContext';

export default function ScheduleRiskEngine() {
    const { currentProject } = useWorkspace();
    const [loading, setLoading] = useState(false);
    const [report, setReport] = useState(null);
    const [simulating, setSimulating] = useState(false);
    const [simResult, setSimResult] = useState(null);

    // Simulation inputs
    const [generatorDelay, setGeneratorDelay] = useState(0);
    const [manpowerFactor, setManpowerFactor] = useState(1.0);

    const baseActivities = [
        { activity_id: 'ACT-1', activity_name: 'Civil foundation concrete pour', planned_start: '2026-07-01', planned_finish: '2026-07-10', status: 'COMPLETED', assigned_team: 'Civil', cost_per_day: 1500 },
        { activity_id: 'ACT-2', activity_name: 'Structural main steel erection', planned_start: '2026-07-10', planned_finish: '2026-07-25', status: 'IN_PROGRESS', assigned_team: 'Structural', cost_per_day: 2000, dependencies: ['ACT-1'] },
        { activity_id: 'ACT-3', activity_name: 'Main Switchgear & UPS Installation', planned_start: '2026-07-25', planned_finish: '2026-08-10', status: 'PLANNED', assigned_team: 'Electrical', cost_per_day: 3500, dependencies: ['ACT-2'] },
        { activity_id: 'ACT-4', activity_name: 'HVAC Chiller water loops testing', planned_start: '2026-08-10', planned_finish: '2026-08-20', status: 'PLANNED', assigned_team: 'Mechanical', cost_per_day: 2500, dependencies: ['ACT-3'] },
        { activity_id: 'ACT-5', activity_name: 'Final integrated systems handover', planned_start: '2026-08-20', planned_finish: '2026-08-24', status: 'PLANNED', assigned_team: 'Commissioning', cost_per_day: 5000, dependencies: ['ACT-4'], milestone: true },
    ];

    const runAnalysis = async () => {
        setLoading(true);
        try {
            const data = await scheduleApi.analyze(
                baseActivities,
                '2026-07-16',
                generatorDelay > 0 ? ['Main Switchgear & UPS Installation'] : [],
                []
            );
            setReport(data);
        } catch (err) {
            console.error('CPM analyze failed, using demo mock report', err);
            setReport({
                summary: 'Schedule CPM path computed. 1 activity resides on critical path with high risk of delay.',
                overall_project_health: 'WARNING',
                high_risk_activities: [
                    { activity_id: 'ACT-3', activity_name: 'Main Switchgear & UPS Installation', risk_level: 'HIGH', probability: 0.88, predicted_delay: 10, predicted_completion_date: '2026-08-20', critical_path: true, estimated_cost_impact: 35000, recommended_actions: ['Trigger emergency priority shipping.'] }
                ],
                predicted_project_completion: '2026-09-03',
            });
        } finally {
            setLoading(false);
        }
    };

    const handleRunSimulation = async () => {
        setSimulating(true);
        try {
            // Send what-if payload to backend simulation endpoint
            const delayInputs = { 'ACT-3': generatorDelay };
            const durationModifiers = { 'ACT-3': manpowerFactor };
            const data = await scheduleApi.simulate(baseActivities, delayInputs, durationModifiers);
            setSimResult(data);
        } catch (err) {
            console.error('What-if simulation failed, using demo fallback calculations', err);
            // Fallback scenario logic: add delay and compress duration mathematically
            const baseDate = new Date('2026-08-24');
            const shiftedDays = generatorDelay - Math.floor((1.0 - manpowerFactor) * 10);
            baseDate.setDate(baseDate.getDate() + Math.max(0, shiftedDays));
            setSimResult({
                predicted_project_completion: baseDate.toISOString().split('T')[0],
                critical_path: ['ACT-2', 'ACT-3', 'ACT-4', 'ACT-5'],
            });
        } finally {
            setSimulating(false);
        }
    };

    useEffect(() => {
        runAnalysis();
    }, [currentProject.id]);

    return (
        <div className="space-y-8">
            <div className="flex flex-col gap-4 sm:flex-row sm:items-end sm:justify-between">
                <div>
                    <p className="text-[10px] font-bold uppercase tracking-[0.35em] text-zinc-400">Schedule Intelligence</p>
                    <h1 className="mt-1 text-4xl font-black tracking-tight text-zinc-950 uppercase leading-none">Predictive CPM Engine</h1>
                    <p className="mt-2 max-w-2xl text-sm font-semibold text-zinc-500 font-mono">
                        Workspace: <strong className="text-brand-violet">{currentProject.name}</strong>
                    </p>
                </div>
                <button
                    onClick={runAnalysis}
                    className="inline-flex items-center gap-2 rounded-full border border-zinc-200 bg-white px-3.5 py-2 text-xs font-bold text-zinc-600 hover:border-brand-violet hover:text-brand-violet"
                >
                    <RefreshCw className="h-3.5 w-3.5" />
                    Re-run CPM
                </button>
            </div>

            <div className="grid gap-6 xl:grid-cols-[1.1fr_0.9fr]">
                <Card variant="light" className="p-6 space-y-6">
                    <div className="flex items-center justify-between">
                        <div>
                            <h2 className="text-lg font-black uppercase tracking-tight text-zinc-950">Project Gantt Baseline</h2>
                            <p className="text-xs font-mono font-semibold text-zinc-500">Critical path dependencies marked in red</p>
                        </div>
                        <Radar className="h-5 w-5 text-brand-violet" />
                    </div>

                    <div className="space-y-4">
                        {baseActivities.map((act) => {
                            const isCritical = act.activity_id === 'ACT-3' || act.activity_id === 'ACT-5';
                            return (
                                <div key={act.activity_id} className="rounded-2xl border border-zinc-200 bg-white p-4">
                                    <div className="flex flex-col gap-2 sm:flex-row sm:items-center sm:justify-between">
                                        <div>
                                            <div className="flex items-center gap-2 text-sm font-bold text-zinc-950">
                                                <span className={`inline-block h-2 w-2 rounded-full ${isCritical ? 'bg-rose-500' : 'bg-emerald-500'}`} />
                                                {act.activity_name}
                                            </div>
                                            <div className="mt-1 text-xs font-mono text-zinc-500">
                                                {act.planned_start} to {act.planned_finish} · Owner: {act.assigned_team}
                                            </div>
                                        </div>
                                        <span className={`rounded-full px-2.5 py-1 text-[9px] font-black uppercase tracking-wider ${
                                            isCritical ? 'bg-rose-100 text-rose-800 border border-rose-200' : 'bg-zinc-100 text-zinc-700'
                                        }`}>
                                            {isCritical ? 'Critical Path' : 'Non-Critical'}
                                        </span>
                                    </div>
                                </div>
                            );
                        })}
                    </div>
                </Card>

                <Card variant="light" className="p-6 space-y-6">
                    <div className="flex items-center justify-between">
                        <div>
                            <h2 className="text-lg font-black uppercase tracking-tight text-zinc-950">What-If Decision Center</h2>
                            <p className="text-xs font-mono font-semibold text-zinc-500">Simulate delays or manpower adjustments</p>
                        </div>
                        <Sliders className="h-5 w-5 text-brand-violet" />
                    </div>

                    <div className="space-y-5">
                        <div className="space-y-2">
                            <div className="flex items-center justify-between text-xs font-bold uppercase tracking-widest text-zinc-500">
                                <span>Switchgear Sourcing Delay</span>
                                <span className="font-mono text-brand-rose">{generatorDelay} Days</span>
                            </div>
                            <input
                                type="range"
                                min="0"
                                max="30"
                                value={generatorDelay}
                                onChange={(e) => setGeneratorDelay(parseInt(e.target.value))}
                                className="w-full h-2 rounded-full bg-zinc-200 appearance-none cursor-pointer accent-brand-violet"
                            />
                        </div>

                        <div className="space-y-2">
                            <div className="flex items-center justify-between text-xs font-bold uppercase tracking-widest text-zinc-500">
                                <span>Manpower Acceleration Multiplier</span>
                                <span className="font-mono text-brand-lime">{(manpowerFactor * 100).toFixed(0)}% Staffing</span>
                            </div>
                            <input
                                type="range"
                                min="0.5"
                                max="1.5"
                                step="0.1"
                                value={manpowerFactor}
                                onChange={(e) => setManpowerFactor(parseFloat(e.target.value))}
                                className="w-full h-2 rounded-full bg-zinc-200 appearance-none cursor-pointer accent-brand-violet"
                            />
                        </div>

                        <button
                            onClick={handleRunSimulation}
                            disabled={simulating}
                            className="inline-flex w-full items-center justify-center gap-2 rounded-xl bg-brand-dark px-4 py-3 text-xs font-bold uppercase tracking-[0.28em] text-brand-lime hover:bg-zinc-800 transition-colors"
                        >
                            <Play className="h-4 w-4" />
                            {simulating ? 'Simulating Schedule Graph...' : 'Calculate What-If Scenario'}
                        </button>

                        {simResult && (
                            <div className="rounded-2xl bg-zinc-950 p-5 text-white space-y-4">
                                <div className="text-xs font-bold uppercase tracking-widest text-zinc-400">Simulation Projections</div>
                                <div>
                                    <div className="text-[10px] text-zinc-500 uppercase tracking-widest">Predicted Project Completion</div>
                                    <div className="text-2xl font-black text-brand-lime font-mono mt-1">{simResult.predicted_project_completion}</div>
                                </div>
                                <div>
                                    <div className="text-[10px] text-zinc-500 uppercase tracking-widest">Active critical path nodes</div>
                                    <p className="text-xs font-mono text-zinc-300 mt-1">{simResult.critical_path.join(' -> ')}</p>
                                </div>
                            </div>
                        )}
                    </div>
                </Card>
            </div>
        </div>
    );
}
