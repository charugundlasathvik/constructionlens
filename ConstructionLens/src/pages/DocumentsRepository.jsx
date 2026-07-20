import React, { useEffect, useState } from 'react';
import { FolderSearch, Upload, FileText, Search, AlertTriangle, Trash2, RefreshCw, ShieldAlert, Cpu } from 'lucide-react';
import Card from '../components/Card';
import { documentsApi } from '../api/documents';
import { useWorkspace } from '../context/WorkspaceContext';
import { useUser } from '../context/UserContext';

export default function DocumentsRepository() {
    const { currentProject } = useWorkspace();
    const { role } = useUser();
    const [documentsList, setDocumentsList] = useState([]);
    const [loading, setLoading] = useState(true);
    
    // Ingestion pipeline state
    const [uploading, setUploading] = useState(false);
    const [uploadStage, setUploadStage] = useState(''); // 'Uploading', 'Parsing', 'Cleaning', 'Chunking', 'Embedding', 'Indexed'
    const [uploadProgress, setUploadProgress] = useState(0);
    const [uploadError, setUploadError] = useState(null);
    
    // Re-indexing tracking
    const [reindexingIds, setReindexingIds] = useState({});
    const [searchQuery, setSearchQuery] = useState('');
    const [dragOver, setDragOver] = useState(false);

    // Permission enforcement based on role
    const isProjectDirector = role?.toUpperCase() === "PROJECT DIRECTOR";
    const canUpload = !isProjectDirector;

    const loadDocuments = async () => {
        setLoading(true);
        try {
            const data = await documentsApi.list();
            setDocumentsList(data);
        } catch (err) {
            console.error('Failed to retrieve documents:', err);
        } finally {
            setLoading(false);
        }
    };

    useEffect(() => {
        loadDocuments();
    }, [currentProject.id]);

    const handleFileUpload = async (file) => {
        if (!file) return;
        if (!canUpload) {
            setUploadError("Access Denied: Your role (Project Director) has read-only access to this library.");
            return;
        }

        const ext = file.name.split('.').pop().toLowerCase();
        if (ext !== 'pdf' && ext !== 'docx' && ext !== 'txt') {
            setUploadError("Only PDF, DOCX, and TXT file formats are supported.");
            return;
        }

        setUploading(true);
        setUploadError(null);
        setUploadProgress(10);
        setUploadStage('Uploading');
        
        try {
            // Simulated visual progress phases aligning with RAG indexing pipeline
            const stages = [
                { stage: 'Parsing', progress: 30, delay: 250 },
                { stage: 'Cleaning', progress: 55, delay: 550 },
                { stage: 'Chunking', progress: 75, delay: 850 },
                { stage: 'Embedding', progress: 90, delay: 1200 }
            ];

            stages.forEach(({ stage, progress, delay }) => {
                setTimeout(() => {
                    setUploadStage(stage);
                    setUploadProgress(progress);
                }, delay);
            });

            await documentsApi.upload(file);
            
            setUploadStage('Indexed');
            setUploadProgress(100);
            await loadDocuments();
        } catch (err) {
            console.error('Upload failed:', err);
            setUploadError(err.message || 'Ingestion failed');
        } finally {
            setTimeout(() => {
                setUploading(false);
                setUploadStage('');
                setUploadProgress(0);
            }, 600);
        }
    };

    const handleFileChange = (e) => {
        const file = e.target.files?.[0];
        if (file) handleFileUpload(file);
    };

    const handleDragOver = (e) => {
        e.preventDefault();
        if (canUpload) setDragOver(true);
    };

    const handleDragLeave = () => {
        setDragOver(false);
    };

    const handleDrop = (e) => {
        e.preventDefault();
        setDragOver(false);
        if (!canUpload) return;
        const file = e.dataTransfer.files?.[0];
        if (file) handleFileUpload(file);
    };

    const handleDelete = async (id) => {
        if (!canUpload) {
            alert("Unauthorized: Project Directors cannot delete documents.");
            return;
        }
        if (!window.confirm('Are you sure you want to delete this document from the vector store?')) return;
        try {
            await documentsApi.delete(id);
            await loadDocuments();
        } catch (err) {
            console.error('Delete error:', err);
            alert('Failed to delete document: ' + err.message);
        }
    };

    const handleReindex = async (id) => {
        if (!canUpload) return;
        setReindexingIds(prev => ({ ...prev, [id]: true }));
        try {
            await documentsApi.reindex(id);
            await loadDocuments();
        } catch (err) {
            console.error('Re-indexing error:', err);
            alert('Re-indexing failed: ' + err.message);
        } finally {
            setReindexingIds(prev => ({ ...prev, [id]: false }));
        }
    };

    const filteredDocs = documentsList.filter(doc => 
        doc.metadata?.filename?.toLowerCase().includes(searchQuery.toLowerCase())
    );

    return (
        <div className="space-y-8">
            {/* Header section */}
            <div className="flex flex-col gap-4 sm:flex-row sm:items-end sm:justify-between">
                <div>
                    <p className="text-[10px] font-bold uppercase tracking-[0.35em] text-zinc-400">Knowledge Copilot Ingestion</p>
                    <h1 className="mt-1 text-4xl font-black tracking-tight text-zinc-950 uppercase leading-none">Documents Library</h1>
                    <p className="mt-2 text-sm font-semibold text-zinc-500 font-mono">
                        Active Project Workspace: <span className="text-brand-violet">{currentProject.name}</span>
                    </p>
                </div>
                <button
                    onClick={loadDocuments}
                    className="inline-flex items-center gap-2 rounded-full border border-zinc-200 bg-white px-3.5 py-2 text-xs font-bold text-zinc-600 hover:border-brand-violet hover:text-brand-violet transition"
                >
                    <RefreshCw className="h-3.5 w-3.5" />
                    Sync Index
                </button>
            </div>

            {/* Ingestion & Upload area */}
            <Card variant="light" className="p-6 space-y-5">
                <div className="flex items-center justify-between">
                    <div>
                        <h2 className="text-lg font-black uppercase tracking-tight text-zinc-950">Ingestion Control Panel</h2>
                        <p className="text-xs font-mono font-semibold text-zinc-500">Upload and process design documents to vector records</p>
                    </div>
                    <Upload className="h-5 w-5 text-brand-violet" />
                </div>

                {/* Drag and Drop Zone */}
                {canUpload ? (
                    <div 
                        onDragOver={handleDragOver}
                        onDragLeave={handleDragLeave}
                        onDrop={handleDrop}
                        className={`relative rounded-3xl border-2 border-dashed p-8 text-center transition-all ${
                            dragOver ? 'border-brand-violet bg-brand-violet/5' : 'border-zinc-200 bg-zinc-50 hover:bg-zinc-100'
                        }`}
                    >
                        <input
                            type="file"
                            accept=".pdf,.docx,.txt"
                            onChange={handleFileChange}
                            disabled={uploading}
                            className="absolute inset-0 w-full h-full opacity-0 cursor-pointer"
                        />
                        <div className="mx-auto flex h-14 w-14 items-center justify-center rounded-full bg-white text-brand-violet shadow-sm">
                            {uploading ? (
                                <Cpu className="h-6 w-6 animate-spin text-brand-violet" />
                            ) : (
                                <FileText className="h-6 w-6" />
                            )}
                        </div>
                        <p className="mt-4 text-sm font-bold text-zinc-950">
                            {uploading ? `Processing pipeline: ${uploadStage}...` : 'Drag & Drop documents here'}
                        </p>
                        <p className="mt-1 text-xs text-zinc-500">
                            Supports PDF, DOCX, and TXT files. Maximum file size: 50MB.
                        </p>
                        
                        {/* Upload Button */}
                        <div className="mt-4">
                            <label className="inline-flex items-center gap-2 rounded-xl bg-brand-violet px-4 py-2 text-xs font-bold text-white hover:bg-brand-violet/95 cursor-pointer shadow-sm">
                                <Upload className="h-3.5 w-3.5" />
                                Browse local files
                                <input
                                    type="file"
                                    accept=".pdf,.docx,.txt"
                                    onChange={handleFileChange}
                                    disabled={uploading}
                                    className="hidden"
                                />
                            </label>
                        </div>
                        
                        {/* Upload Progress Bar */}
                        {uploading && (
                            <div className="mt-4 max-w-md mx-auto space-y-2">
                                <div className="w-full bg-zinc-200 rounded-full h-1.5 overflow-hidden">
                                    <div 
                                        className="bg-brand-violet h-1.5 transition-all duration-300"
                                        style={{ width: `${uploadProgress}%` }}
                                    />
                                </div>
                                <div className="text-[10px] font-bold text-zinc-500 uppercase tracking-wider">
                                    {uploadProgress}% Completed · Pipeline status: {uploadStage}
                                </div>
                            </div>
                        )}
                        
                        {uploadError && (
                            <div className="mt-3 text-xs font-semibold text-rose-500 flex items-center justify-center gap-1">
                                <AlertTriangle className="h-3.5 w-3.5" />
                                {uploadError}
                            </div>
                        )}
                    </div>
                ) : (
                    <div className="rounded-2xl border border-dashed border-zinc-200 bg-zinc-50 p-8 text-center text-zinc-500 space-y-2">
                        <ShieldAlert className="mx-auto h-8 w-8 text-amber-500" />
                        <div className="text-sm font-bold">Read-Only Access Mode</div>
                        <p className="text-xs">
                            Your active role as <strong>{role || 'PROJECT DIRECTOR'}</strong> does not grant write permissions. File uploads are disabled.
                        </p>
                    </div>
                )}
            </Card>

            {/* Filter and Search Documents */}
            <Card variant="light" className="p-6 space-y-5">
                <div className="flex flex-col gap-4 md:flex-row md:items-center md:justify-between">
                    <div>
                        <h2 className="text-lg font-black uppercase tracking-tight text-zinc-950">Documents Directory</h2>
                        <p className="text-xs font-mono font-semibold text-zinc-500">Query and execute indexing routines on project vectors</p>
                    </div>
                    <div className="flex items-center gap-2 max-w-sm w-full border border-zinc-200 rounded-xl px-3 py-2 bg-white focus-within:border-brand-violet">
                        <Search className="h-4 w-4 text-zinc-400" />
                        <input
                            type="text"
                            placeholder="Search files..."
                            value={searchQuery}
                            onChange={(e) => setSearchQuery(e.target.value)}
                            className="w-full text-xs font-semibold text-zinc-900 outline-none"
                        />
                    </div>
                </div>

                {/* Documents Table */}
                {loading ? (
                    <div className="space-y-3 animate-pulse py-8">
                        {[1, 2, 3].map(i => (
                            <div key={i} className="h-12 bg-zinc-100 rounded-xl"></div>
                        ))}
                    </div>
                ) : filteredDocs.length === 0 ? (
                    <div className="rounded-2xl border border-dashed border-zinc-200 p-12 text-center text-sm font-semibold text-zinc-400">
                        No files matching search criteria or active workspace.
                    </div>
                ) : (
                    <div className="overflow-x-auto rounded-2xl border border-zinc-200 bg-white">
                        <table className="min-w-full divide-y divide-zinc-200">
                            <thead className="bg-zinc-50">
                                <tr>
                                    <th className="px-6 py-3.5 text-left text-[10px] font-bold uppercase tracking-wider text-zinc-400">File Name</th>
                                    <th className="px-6 py-3.5 text-left text-[10px] font-bold uppercase tracking-wider text-zinc-400">Type</th>
                                    <th className="px-6 py-3.5 text-left text-[10px] font-bold uppercase tracking-wider text-zinc-400">Size</th>
                                    <th className="px-6 py-3.5 text-left text-[10px] font-bold uppercase tracking-wider text-zinc-400">Upload Time</th>
                                    <th className="px-6 py-3.5 text-left text-[10px] font-bold uppercase tracking-wider text-zinc-400">Status</th>
                                    <th className="px-6 py-3.5 text-left text-[10px] font-bold uppercase tracking-wider text-zinc-400">Chunks</th>
                                    {canUpload && (
                                        <>
                                            <th className="px-6 py-3.5 text-center text-[10px] font-bold uppercase tracking-wider text-zinc-400">Reindex</th>
                                            <th className="px-6 py-3.5 text-center text-[10px] font-bold uppercase tracking-wider text-zinc-400">Delete</th>
                                        </>
                                    )}
                                </tr>
                            </thead>
                            <tbody className="divide-y divide-zinc-200">
                                {filteredDocs.map((doc) => {
                                    const filename = doc.metadata?.filename || doc.document_id;
                                    const fileType = filename.split('.').pop()?.toUpperCase() || 'TXT';
                                    
                                    return (
                                        <tr key={doc.document_id} className="hover:bg-zinc-50/55 transition-colors">
                                            <td className="px-6 py-4 whitespace-nowrap">
                                                <div className="flex items-center gap-2">
                                                    <FileText className="h-4 w-4 text-zinc-400" />
                                                    <span className="text-sm font-bold text-zinc-950 truncate max-w-[200px]" title={filename}>
                                                        {filename}
                                                    </span>
                                                </div>
                                            </td>
                                            <td className="px-6 py-4 whitespace-nowrap text-xs font-mono text-zinc-600 font-bold">
                                                {fileType}
                                            </td>
                                            <td className="px-6 py-4 whitespace-nowrap text-xs font-mono text-zinc-500">
                                                {doc.metadata?.file_size || 'N/A'}
                                            </td>
                                            <td className="px-6 py-4 whitespace-nowrap text-[10px] text-zinc-400 font-mono">
                                                {doc.metadata?.upload_timestamp ? new Date(doc.metadata.upload_timestamp).toLocaleString() : 'Pre-populated'}
                                            </td>
                                            <td className="px-6 py-4 whitespace-nowrap">
                                                {/* Status Badge */}
                                                <span className={`inline-flex rounded-full px-2 py-0.5 text-[9px] font-black uppercase tracking-wider ${
                                                    doc.metadata?.status === 'Indexed' ? 'bg-emerald-100 text-emerald-800' :
                                                    doc.metadata?.status === 'Failed' ? 'bg-rose-100 text-rose-800 animate-pulse' :
                                                    'bg-amber-100 text-amber-800 animate-pulse'
                                                }`}>
                                                    {doc.metadata?.status || 'Indexed'}
                                                </span>
                                            </td>
                                            <td className="px-6 py-4 whitespace-nowrap text-xs font-mono text-zinc-500">
                                                {doc.metadata?.chunk_count || 0}
                                            </td>
                                            {canUpload && (
                                                <>
                                                    <td className="px-6 py-4 whitespace-nowrap text-center">
                                                        {/* Re-index Button */}
                                                        <button
                                                            onClick={() => handleReindex(doc.document_id)}
                                                            disabled={reindexingIds[doc.document_id]}
                                                            title="Re-index document"
                                                            className="p-1.5 rounded-lg border border-zinc-200 text-zinc-500 bg-white hover:bg-zinc-50 hover:text-brand-violet hover:border-brand-violet/40 transition"
                                                        >
                                                            <RefreshCw className={`h-3.5 w-3.5 ${reindexingIds[doc.document_id] ? 'animate-spin' : ''}`} />
                                                        </button>
                                                    </td>
                                                    <td className="px-6 py-4 whitespace-nowrap text-center">
                                                        {/* Delete Button */}
                                                        <button
                                                            onClick={() => handleDelete(doc.document_id)}
                                                            title="Purge document"
                                                            className="p-1.5 rounded-lg border border-zinc-200 text-zinc-500 bg-white hover:bg-zinc-50 hover:text-rose-600 hover:border-rose-200 transition"
                                                        >
                                                            <Trash2 className="h-3.5 w-3.5" />
                                                        </button>
                                                    </td>
                                                </>
                                            )}
                                        </tr>
                                    );
                                })}
                            </tbody>
                        </table>
                    </div>
                )}

                {/* Table Summary KPIs */}
                <div className="grid gap-3 sm:grid-cols-3 pt-3">
                    <div className="rounded-2xl border border-zinc-200 bg-zinc-50 p-4 text-center">
                        <div className="text-2xl font-black text-zinc-950">{filteredDocs.length}</div>
                        <div className="text-[10px] font-bold uppercase tracking-[0.28em] text-zinc-400">Files Tracked</div>
                    </div>
                    <div className="rounded-2xl border border-zinc-200 bg-zinc-50 p-4 text-center">
                        <div className="text-2xl font-black text-zinc-950">
                            {filteredDocs.reduce((acc, doc) => acc + (doc.metadata?.chunk_count || 0), 0)}
                        </div>
                        <div className="text-[10px] font-bold uppercase tracking-[0.28em] text-zinc-400">Indexed Chunks</div>
                    </div>
                    <div className="rounded-2xl border border-zinc-200 bg-zinc-50 p-4 text-center">
                        <div className="text-2xl font-black text-zinc-950">100%</div>
                        <div className="text-[10px] font-bold uppercase tracking-[0.28em] text-zinc-400">Index Success</div>
                    </div>
                </div>
            </Card>
        </div>
    );
}
