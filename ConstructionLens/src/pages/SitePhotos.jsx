import React, { useState, useEffect, useRef } from 'react';
import {
    Camera,
    Upload,
    Search,
    Filter,
    X,
    CheckCircle2,
    AlertCircle,
    Trash2,
    Edit3,
    Maximize2,
    Download,
    Tag,
    MapPin,
    User,
    Calendar,
    Briefcase,
    Activity,
    Layers,
    ShieldCheck,
    Wrench,
    FileText,
    Sparkles,
    Eye,
    Plus,
    RefreshCw
} from 'lucide-react';
import { useUser } from '../context/UserContext';
import {
    fetchPhotos,
    fetchPhotoDashboardStats,
    uploadPhoto,
    updatePhoto,
    deletePhoto
} from '../api/photos';

const CATEGORIES = [
    'All',
    'Progress',
    'Electrical',
    'Mechanical',
    'Civil',
    'QA/QC',
    'Commissioning',
    'Safety',
    'General'
];

const ROLES = [
    'All',
    'PROJECT DIRECTOR',
    'PROJECT MANAGER',
    'PLANNING ENGINEER',
    'QA/QC ENGINEER',
    'COMMISSIONING ENGINEER'
];

const ROLE_COLORS = {
    'PROJECT DIRECTOR': 'bg-purple-500/10 text-purple-400 border-purple-500/30',
    'PROJECT MANAGER': 'bg-blue-500/10 text-blue-400 border-blue-500/30',
    'PLANNING ENGINEER': 'bg-amber-500/10 text-amber-400 border-amber-500/30',
    'QA/QC ENGINEER': 'bg-emerald-500/10 text-emerald-400 border-emerald-500/30',
    'COMMISSIONING ENGINEER': 'bg-cyan-500/10 text-cyan-400 border-cyan-500/30',
};

const CATEGORY_COLORS = {
    'Progress': 'bg-blue-500/15 text-blue-300 border-blue-500/30',
    'Electrical': 'bg-amber-500/15 text-amber-300 border-amber-500/30',
    'Mechanical': 'bg-cyan-500/15 text-cyan-300 border-cyan-500/30',
    'Civil': 'bg-orange-500/15 text-orange-300 border-orange-500/30',
    'QA/QC': 'bg-emerald-500/15 text-emerald-300 border-emerald-500/30',
    'Commissioning': 'bg-indigo-500/15 text-indigo-300 border-indigo-500/30',
    'Safety': 'bg-rose-500/15 text-rose-300 border-rose-500/30',
    'General': 'bg-zinc-500/15 text-zinc-300 border-zinc-500/30',
};

export default function SitePhotos() {
    const { role, profile } = useUser();
    const currentUserName = profile?.name || 'Administrator';
    const currentUserRole = role || 'PROJECT DIRECTOR';

    const [activeTab, setActiveTab] = useState('gallery'); // 'gallery', 'upload', 'dashboard'
    const [photos, setPhotos] = useState([]);
    const [stats, setStats] = useState(null);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState(null);

    // Filter state
    const [selectedCategory, setSelectedCategory] = useState('All');
    const [selectedRole, setSelectedRole] = useState('All');
    const [searchQuery, setSearchQuery] = useState('');
    const [locationFilter, setLocationFilter] = useState('');

    // Modal state for full-screen inspection & edit
    const [selectedPhoto, setSelectedPhoto] = useState(null);
    const [isEditing, setIsEditing] = useState(false);
    const [editCaption, setEditCaption] = useState('');
    const [editCategory, setEditCategory] = useState('');
    const [editLocation, setEditLocation] = useState('');
    const [editQaRemarks, setEditQaRemarks] = useState('');
    const [editCommissioningNotes, setEditCommissioningNotes] = useState('');
    const [actionMessage, setActionMessage] = useState(null);

    // Upload State
    const [uploadFiles, setUploadFiles] = useState([]);
    const [uploadCaption, setUploadCaption] = useState('');
    const [uploadCategory, setUploadCategory] = useState('Progress');
    const [uploadLocation, setUploadLocation] = useState('Central Utility Plant');
    const [uploadEquipment, setUploadEquipment] = useState('');
    const [uploadDiscipline, setUploadDiscipline] = useState('General');
    const [uploadTags, setUploadTags] = useState('SiteProgress,Inspection');
    const [isUploading, setIsUploading] = useState(false);
    const [uploadProgress, setUploadProgress] = useState(0);
    const fileInputRef = useRef(null);

    const loadData = async () => {
        setLoading(true);
        setError(null);
        try {
            const [photoRes, statsRes] = await Promise.all([
                fetchPhotos({
                    category: selectedCategory,
                    user_role: selectedRole,
                    location: locationFilter,
                    search: searchQuery,
                }),
                fetchPhotoDashboardStats()
            ]);
            setPhotos(photoRes.photos || []);
            setStats(statsRes);
        } catch (err) {
            console.error('Error loading site photos:', err);
            setError(err.message || 'Failed to load site photos');
        } finally {
            setLoading(false);
        }
    };

    useEffect(() => {
        loadData();
    }, [selectedCategory, selectedRole, searchQuery, locationFilter]);

    // Drag & Drop handlers
    const handleDragOver = (e) => {
        e.preventDefault();
    };

    const handleDrop = (e) => {
        e.preventDefault();
        if (e.dataTransfer.files && e.dataTransfer.files.length > 0) {
            const validFiles = Array.from(e.dataTransfer.files).filter(f => f.type.startsWith('image/'));
            if (validFiles.length > 0) {
                setUploadFiles(prev => [...prev, ...validFiles]);
            }
        }
    };

    const handleFileSelect = (e) => {
        if (e.target.files && e.target.files.length > 0) {
            const validFiles = Array.from(e.target.files).filter(f => f.type.startsWith('image/'));
            setUploadFiles(prev => [...prev, ...validFiles]);
        }
    };

    const removeFileFromUpload = (index) => {
        setUploadFiles(prev => prev.filter((_, i) => i !== index));
    };

    const handleUploadSubmit = async (e) => {
        e.preventDefault();
        if (uploadFiles.length === 0) {
            alert('Please select at least one photo file to upload.');
            return;
        }

        setIsUploading(true);
        setUploadProgress(10);

        try {
            for (let i = 0; i < uploadFiles.length; i++) {
                const file = uploadFiles[i];
                const formData = new FormData();
                formData.append('file', file);
                formData.append('caption', uploadCaption || `${file.name} - Site photo`);
                formData.append('category', uploadCategory);
                formData.append('location', uploadLocation);
                formData.append('uploaded_by', currentUserName);
                formData.append('user_role', currentUserRole);
                formData.append('equipment_name', uploadEquipment);
                formData.append('discipline', uploadDiscipline);
                formData.append('tags', uploadTags);

                await uploadPhoto(formData, currentUserName, currentUserRole);
                setUploadProgress(Math.round(((i + 1) / uploadFiles.length) * 100));
            }

            setActionMessage({ type: 'success', text: `Successfully uploaded ${uploadFiles.length} photo(s)!` });
            setUploadFiles([]);
            setUploadCaption('');
            setActiveTab('gallery');
            loadData();
        } catch (err) {
            console.error('Upload error:', err);
            setActionMessage({ type: 'error', text: err.message || 'Upload failed' });
        } finally {
            setIsUploading(false);
            setUploadProgress(0);
        }
    };

    const handleDeletePhoto = async (photoId) => {
        if (!window.confirm('Are you sure you want to delete this site photograph?')) {
            return;
        }

        try {
            await deletePhoto(photoId, currentUserName, currentUserRole);
            setActionMessage({ type: 'success', text: 'Photo deleted successfully.' });
            setSelectedPhoto(null);
            loadData();
        } catch (err) {
            alert(err.message || 'Permission Denied: Failed to delete photo.');
        }
    };

    const handleOpenInspector = (photo) => {
        setSelectedPhoto(photo);
        setEditCaption(photo.caption || '');
        setEditCategory(photo.category || 'General');
        setEditLocation(photo.location || '');
        setEditQaRemarks(photo.qa_remarks || '');
        setEditCommissioningNotes(photo.commissioning_notes || '');
        setIsEditing(false);
    };

    const handleSaveMetadata = async () => {
        if (!selectedPhoto) return;
        try {
            const updated = await updatePhoto(
                selectedPhoto.photo_id,
                {
                    caption: editCaption,
                    category: editCategory,
                    location: editLocation,
                    qa_remarks: editQaRemarks,
                    commissioning_notes: editCommissioningNotes,
                },
                currentUserName,
                currentUserRole
            );
            setSelectedPhoto(updated);
            setIsEditing(false);
            setActionMessage({ type: 'success', text: 'Photo metadata updated.' });
            loadData();
        } catch (err) {
            alert(err.message || 'Failed to update photo metadata.');
        }
    };

    // Permission checks
    const canDeletePhoto = (photo) => {
        if (currentUserRole === 'PROJECT DIRECTOR' || currentUserRole === 'PROJECT MANAGER') return true;
        if (currentUserRole === 'PLANNING ENGINEER' && photo.uploaded_by?.toLowerCase() === currentUserName.toLowerCase()) return true;
        return false;
    };

    return (
        <div className="space-y-6">
            {/* Header Banner */}
            <div className="rounded-2xl border border-zinc-800 bg-zinc-900/90 p-6 shadow-xl backdrop-blur-xl">
                <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
                    <div>
                        <div className="flex items-center gap-2.5">
                            <div className="p-2.5 rounded-xl bg-amber-500/10 border border-amber-500/20 text-amber-400">
                                <Camera className="h-6 w-6" />
                            </div>
                            <div>
                                <h1 className="text-2xl font-black tracking-tight text-white uppercase font-mono">
                                    Site Photo Management
                                </h1>
                                <p className="text-xs text-zinc-400 mt-0.5">
                                    Role-Based Construction Site Photograph Repository & Visual Inspection Logs
                                </p>
                            </div>
                        </div>
                    </div>

                    <div className="flex items-center gap-3">
                        <div className={`px-3 py-1.5 rounded-lg border text-xs font-semibold uppercase tracking-wider ${ROLE_COLORS[currentUserRole] || 'bg-zinc-800 text-zinc-300'}`}>
                            {currentUserRole}
                        </div>
                        <button
                            onClick={() => setActiveTab('upload')}
                            className="flex items-center gap-2 px-4 py-2 rounded-xl bg-amber-500 text-zinc-950 font-bold text-xs uppercase tracking-wider hover:bg-amber-400 transition-colors shadow-lg shadow-amber-500/10"
                        >
                            <Plus className="h-4 w-4" /> Upload Photo
                        </button>
                    </div>
                </div>

                {/* Status Message Banner */}
                {actionMessage && (
                    <div className={`mt-4 p-3.5 rounded-xl text-xs font-medium flex items-center justify-between border ${actionMessage.type === 'success' ? 'bg-emerald-500/10 border-emerald-500/30 text-emerald-400' : 'bg-rose-500/10 border-rose-500/30 text-rose-400'}`}>
                        <div className="flex items-center gap-2">
                            {actionMessage.type === 'success' ? <CheckCircle2 className="h-4 w-4" /> : <AlertCircle className="h-4 w-4" />}
                            <span>{actionMessage.text}</span>
                        </div>
                        <button onClick={() => setActionMessage(null)} className="text-zinc-400 hover:text-white">
                            <X className="h-4 w-4" />
                        </button>
                    </div>
                )}

                {/* Sub Navigation Tabs */}
                <div className="flex items-center gap-2 mt-6 border-b border-zinc-800 pb-0">
                    <button
                        onClick={() => setActiveTab('gallery')}
                        className={`px-4 py-2.5 text-xs font-bold uppercase tracking-wider border-b-2 transition-all flex items-center gap-2 ${activeTab === 'gallery' ? 'border-amber-400 text-amber-400 bg-amber-400/5' : 'border-transparent text-zinc-400 hover:text-white'}`}
                    >
                        <Layers className="h-4 w-4" /> Photo Gallery ({photos.length})
                    </button>
                    <button
                        onClick={() => setActiveTab('upload')}
                        className={`px-4 py-2.5 text-xs font-bold uppercase tracking-wider border-b-2 transition-all flex items-center gap-2 ${activeTab === 'upload' ? 'border-amber-400 text-amber-400 bg-amber-400/5' : 'border-transparent text-zinc-400 hover:text-white'}`}
                    >
                        <Upload className="h-4 w-4" /> Upload Studio
                    </button>
                    <button
                        onClick={() => setActiveTab('dashboard')}
                        className={`px-4 py-2.5 text-xs font-bold uppercase tracking-wider border-b-2 transition-all flex items-center gap-2 ${activeTab === 'dashboard' ? 'border-amber-400 text-amber-400 bg-amber-400/5' : 'border-transparent text-zinc-400 hover:text-white'}`}
                    >
                        <Activity className="h-4 w-4" /> Analytics & Logs
                    </button>
                </div>
            </div>

            {/* TAB 1: PHOTO GALLERY VIEW */}
            {activeTab === 'gallery' && (
                <div className="space-y-6">
                    {/* Filters & Search Controls */}
                    <div className="rounded-xl border border-zinc-800 bg-zinc-900/60 p-4 space-y-4">
                        <div className="flex flex-col md:flex-row gap-3 items-center justify-between">
                            {/* Search bar */}
                            <div className="relative w-full md:w-80">
                                <Search className="absolute left-3 top-2.5 h-4 w-4 text-zinc-500" />
                                <input
                                    type="text"
                                    placeholder="Search caption, location, equipment..."
                                    value={searchQuery}
                                    onChange={(e) => setSearchQuery(e.target.value)}
                                    className="w-full pl-9 pr-4 py-2 rounded-lg bg-zinc-950 border border-zinc-800 text-xs text-white placeholder-zinc-500 focus:outline-none focus:border-amber-500"
                                />
                            </div>

                            {/* Category Filter Pills */}
                            <div className="flex items-center gap-1.5 overflow-x-auto w-full md:w-auto pb-1 md:pb-0">
                                <span className="text-[10px] font-bold text-zinc-500 uppercase tracking-widest mr-1">Category:</span>
                                {CATEGORIES.map(cat => (
                                    <button
                                        key={cat}
                                        onClick={() => setSelectedCategory(cat)}
                                        className={`px-2.5 py-1 rounded-md text-[11px] font-medium transition-all ${selectedCategory === cat ? 'bg-amber-500 text-zinc-950 font-bold' : 'bg-zinc-800/80 text-zinc-400 hover:text-white'}`}
                                    >
                                        {cat}
                                    </button>
                                ))}
                            </div>
                        </div>

                        {/* Secondary Role & Location Filter */}
                        <div className="flex flex-wrap items-center gap-4 text-xs pt-2 border-t border-zinc-800/60">
                            <div className="flex items-center gap-2">
                                <span className="text-zinc-500 font-medium">Uploader Role:</span>
                                <select
                                    value={selectedRole}
                                    onChange={(e) => setSelectedRole(e.target.value)}
                                    className="bg-zinc-950 border border-zinc-800 text-zinc-300 rounded-md px-2 py-1 focus:outline-none focus:border-amber-500 text-xs"
                                >
                                    {ROLES.map(r => <option key={r} value={r}>{r}</option>)}
                                </select>
                            </div>

                            <div className="flex items-center gap-2">
                                <span className="text-zinc-500 font-medium">Location:</span>
                                <input
                                    type="text"
                                    placeholder="e.g. DH-01, CUP..."
                                    value={locationFilter}
                                    onChange={(e) => setLocationFilter(e.target.value)}
                                    className="bg-zinc-950 border border-zinc-800 text-zinc-300 rounded-md px-2.5 py-1 text-xs focus:outline-none focus:border-amber-500 w-36"
                                />
                            </div>

                            <button
                                onClick={loadData}
                                className="ml-auto text-xs text-amber-400 hover:text-amber-300 flex items-center gap-1.5 font-semibold"
                            >
                                <RefreshCw className="h-3.5 w-3.5" /> Refresh List
                            </button>
                        </div>
                    </div>

                    {/* Photos Responsive Grid */}
                    {loading ? (
                        <div className="py-20 text-center text-zinc-500 text-xs font-mono animate-pulse">
                            Loading site photographs...
                        </div>
                    ) : photos.length === 0 ? (
                        <div className="rounded-2xl border border-dashed border-zinc-800 p-12 text-center">
                            <Camera className="h-10 w-10 text-zinc-600 mx-auto mb-3" />
                            <h3 className="text-sm font-bold text-white uppercase tracking-wider">No Site Photos Found</h3>
                            <p className="text-xs text-zinc-500 mt-1">Try resetting your filter parameters or upload a new photo.</p>
                        </div>
                    ) : (
                        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-5">
                            {photos.map((photo) => (
                                <div
                                    key={photo.photo_id}
                                    className="group rounded-2xl border border-zinc-800 bg-zinc-900/80 overflow-hidden shadow-lg hover:border-zinc-700 transition-all duration-300 flex flex-col"
                                >
                                    {/* Image Container */}
                                    <div className="relative aspect-video bg-zinc-950 overflow-hidden cursor-pointer" onClick={() => handleOpenInspector(photo)}>
                                        <img
                                            src={photo.file_url}
                                            alt={photo.caption}
                                            className="w-full h-full object-cover group-hover:scale-105 transition-transform duration-500"
                                            onError={(e) => {
                                                e.target.src = '/1.webp'; // Fallback sample image
                                            }}
                                        />
                                        <div className="absolute inset-0 bg-gradient-to-t from-zinc-950/80 via-transparent to-transparent opacity-0 group-hover:opacity-100 transition-opacity flex items-end p-3">
                                            <button className="text-xs font-bold text-white bg-amber-500/90 hover:bg-amber-400 text-zinc-950 px-3 py-1.5 rounded-lg flex items-center gap-1.5 shadow-md">
                                                <Eye className="h-3.5 w-3.5" /> Inspect Photo
                                            </button>
                                        </div>

                                        {/* Category Badge Overlay */}
                                        <div className="absolute top-2.5 left-2.5">
                                            <span className={`px-2.5 py-1 rounded-md text-[10px] font-extrabold uppercase tracking-wider border shadow-md ${CATEGORY_COLORS[photo.category] || CATEGORY_COLORS['General']}`}>
                                                {photo.category}
                                            </span>
                                        </div>

                                        {/* QA / Inspection Status Pill */}
                                        {photo.inspection_status && (
                                            <div className="absolute top-2.5 right-2.5">
                                                <span className={`px-2 py-0.5 rounded text-[9px] font-extrabold uppercase tracking-widest ${photo.inspection_status === 'Passed' ? 'bg-emerald-500 text-zinc-950' : 'bg-rose-500 text-white'}`}>
                                                    {photo.inspection_status}
                                                </span>
                                            </div>
                                        )}
                                    </div>

                                    {/* Content Card Body */}
                                    <div className="p-4 flex-1 flex flex-col justify-between space-y-3">
                                        <div>
                                            <h4 className="text-xs font-bold text-white line-clamp-2 leading-relaxed" title={photo.caption}>
                                                {photo.caption}
                                            </h4>
                                            <div className="flex items-center gap-1.5 text-[11px] text-zinc-400 mt-2">
                                                <MapPin className="h-3.5 w-3.5 text-amber-500 shrink-0" />
                                                <span className="truncate">{photo.location}</span>
                                            </div>
                                        </div>

                                        {/* Uploader & Timestamp Footer */}
                                        <div className="pt-3 border-t border-zinc-800/80 flex items-center justify-between text-[10px]">
                                            <div className="flex items-center gap-1.5">
                                                <User className="h-3 w-3 text-zinc-500" />
                                                <span className="text-zinc-300 font-medium truncate max-w-[100px]">{photo.uploaded_by}</span>
                                            </div>
                                            <span className="text-zinc-500">{new Date(photo.upload_timestamp).toLocaleDateString()}</span>
                                        </div>
                                    </div>
                                </div>
                            ))}
                        </div>
                    )}
                </div>
            )}

            {/* TAB 2: UPLOAD STUDIO */}
            {activeTab === 'upload' && (
                <div className="max-w-3xl mx-auto rounded-2xl border border-zinc-800 bg-zinc-900/90 p-8 space-y-6 shadow-2xl">
                    <div>
                        <h2 className="text-lg font-black text-white uppercase tracking-wide flex items-center gap-2">
                            <Upload className="h-5 w-5 text-amber-400" /> Photo Upload Studio
                        </h2>
                        <p className="text-xs text-zinc-400 mt-1">
                            Upload construction site progress, QA/QC evidence, or commissioning documentation (JPG, PNG, WEBP max 10MB).
                        </p>
                    </div>

                    <form onSubmit={handleUploadSubmit} className="space-y-6">
                        {/* Drag and Drop Zone */}
                        <div
                            onDragOver={handleDragOver}
                            onDrop={handleDrop}
                            onClick={() => fileInputRef.current?.click()}
                            className="border-2 border-dashed border-zinc-700 hover:border-amber-400/60 rounded-2xl p-8 text-center bg-zinc-950/60 cursor-pointer transition-colors group"
                        >
                            <input
                                type="file"
                                ref={fileInputRef}
                                onChange={handleFileSelect}
                                accept="image/jpeg,image/png,image/webp"
                                multiple
                                className="hidden"
                            />
                            <div className="p-3.5 rounded-2xl bg-amber-500/10 text-amber-400 w-fit mx-auto group-hover:scale-110 transition-transform">
                                <Camera className="h-8 w-8" />
                            </div>
                            <h3 className="text-sm font-bold text-white mt-4 uppercase tracking-wider">
                                Drag & Drop Photos Here or Click to Browse
                            </h3>
                            <p className="text-xs text-zinc-500 mt-1">
                                Supports JPG, JPEG, PNG, WEBP formats up to 10 MB per image file.
                            </p>
                        </div>

                        {/* Selected Files Preview List */}
                        {uploadFiles.length > 0 && (
                            <div className="space-y-2">
                                <label className="text-xs font-bold text-zinc-400 uppercase tracking-wider">
                                    Selected Files ({uploadFiles.length}):
                                </label>
                                <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
                                    {uploadFiles.map((file, idx) => (
                                        <div key={idx} className="relative rounded-xl border border-zinc-800 bg-zinc-950 p-2 text-xs flex items-center justify-between">
                                            <span className="truncate text-zinc-300 font-mono">{file.name}</span>
                                            <button
                                                type="button"
                                                onClick={() => removeFileFromUpload(idx)}
                                                className="text-zinc-500 hover:text-rose-400 ml-1"
                                            >
                                                <X className="h-3.5 w-3.5" />
                                            </button>
                                        </div>
                                    ))}
                                </div>
                            </div>
                        )}

                        {/* Metadata Inputs */}
                        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                            <div className="space-y-1.5 md:col-span-2">
                                <label className="text-xs font-bold text-zinc-300 uppercase">Caption / Description *</label>
                                <textarea
                                    required
                                    rows={2}
                                    placeholder="Enter descriptive caption detailing site observation or milestone..."
                                    value={uploadCaption}
                                    onChange={(e) => setUploadCaption(e.target.value)}
                                    className="w-full rounded-xl bg-zinc-950 border border-zinc-800 px-3.5 py-2 text-xs text-white placeholder-zinc-500 focus:outline-none focus:border-amber-500"
                                />
                            </div>

                            <div className="space-y-1.5">
                                <label className="text-xs font-bold text-zinc-300 uppercase">Category *</label>
                                <select
                                    value={uploadCategory}
                                    onChange={(e) => setUploadCategory(e.target.value)}
                                    className="w-full rounded-xl bg-zinc-950 border border-zinc-800 px-3 py-2 text-xs text-white focus:outline-none focus:border-amber-500"
                                >
                                    {CATEGORIES.filter(c => c !== 'All').map(cat => <option key={cat} value={cat}>{cat}</option>)}
                                </select>
                            </div>

                            <div className="space-y-1.5">
                                <label className="text-xs font-bold text-zinc-300 uppercase">Location *</label>
                                <input
                                    type="text"
                                    required
                                    placeholder="e.g. Data Hall DH-01, CUP Roof..."
                                    value={uploadLocation}
                                    onChange={(e) => setUploadLocation(e.target.value)}
                                    className="w-full rounded-xl bg-zinc-950 border border-zinc-800 px-3.5 py-2 text-xs text-white placeholder-zinc-500 focus:outline-none focus:border-amber-500"
                                />
                            </div>

                            <div className="space-y-1.5">
                                <label className="text-xs font-bold text-zinc-300 uppercase">Equipment Name / Tag</label>
                                <input
                                    type="text"
                                    placeholder="e.g. Vertiv UPS 1200kVA, Chiller CVHF-01..."
                                    value={uploadEquipment}
                                    onChange={(e) => setUploadEquipment(e.target.value)}
                                    className="w-full rounded-xl bg-zinc-950 border border-zinc-800 px-3.5 py-2 text-xs text-white placeholder-zinc-500 focus:outline-none focus:border-amber-500"
                                />
                            </div>

                            <div className="space-y-1.5">
                                <label className="text-xs font-bold text-zinc-300 uppercase">Milestone / Keywords Tags</label>
                                <input
                                    type="text"
                                    placeholder="Comma separated tags e.g. Milestone, Inspection"
                                    value={uploadTags}
                                    onChange={(e) => setUploadTags(e.target.value)}
                                    className="w-full rounded-xl bg-zinc-950 border border-zinc-800 px-3.5 py-2 text-xs text-white placeholder-zinc-500 focus:outline-none focus:border-amber-500"
                                />
                            </div>
                        </div>

                        {/* Progress Bar */}
                        {isUploading && (
                            <div className="space-y-1">
                                <div className="flex justify-between text-xs text-zinc-400">
                                    <span>Uploading...</span>
                                    <span>{uploadProgress}%</span>
                                </div>
                                <div className="w-full bg-zinc-800 h-2 rounded-full overflow-hidden">
                                    <div className="bg-amber-400 h-full transition-all duration-300" style={{ width: `${uploadProgress}%` }} />
                                </div>
                            </div>
                        )}

                        <button
                            type="submit"
                            disabled={isUploading}
                            className="w-full py-3 rounded-xl bg-amber-500 text-zinc-950 font-bold text-xs uppercase tracking-wider hover:bg-amber-400 transition-colors shadow-xl disabled:opacity-50"
                        >
                            {isUploading ? 'Processing Upload...' : 'Submit Photo Upload'}
                        </button>
                    </form>
                </div>
            )}

            {/* TAB 3: ANALYTICS & LOGS */}
            {activeTab === 'dashboard' && stats && (
                <div className="space-y-6">
                    {/* Stat Cards */}
                    <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
                        <div className="rounded-2xl border border-zinc-800 bg-zinc-900/80 p-5 space-y-1">
                            <span className="text-[10px] font-bold text-zinc-500 uppercase tracking-widest">Total Site Photos</span>
                            <div className="text-2xl font-black text-white font-mono">{stats.total_photos}</div>
                        </div>

                        <div className="rounded-2xl border border-zinc-800 bg-zinc-900/80 p-5 space-y-1">
                            <span className="text-[10px] font-bold text-zinc-500 uppercase tracking-widest">Recent Uploads</span>
                            <div className="text-2xl font-black text-amber-400 font-mono">{stats.recent_uploads_count}</div>
                        </div>

                        <div className="rounded-2xl border border-zinc-800 bg-zinc-900/80 p-5 space-y-1">
                            <span className="text-[10px] font-bold text-zinc-500 uppercase tracking-widest">QA/QC Evidence</span>
                            <div className="text-2xl font-black text-emerald-400 font-mono">
                                {stats.photos_by_category['QA/QC'] || 0}
                            </div>
                        </div>

                        <div className="rounded-2xl border border-zinc-800 bg-zinc-900/80 p-5 space-y-1">
                            <span className="text-[10px] font-bold text-zinc-500 uppercase tracking-widest">Commissioning Logs</span>
                            <div className="text-2xl font-black text-indigo-400 font-mono">
                                {stats.photos_by_category['Commissioning'] || 0}
                            </div>
                        </div>
                    </div>

                    {/* Category Breakdown Table */}
                    <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                        <div className="rounded-2xl border border-zinc-800 bg-zinc-900/80 p-6 space-y-4">
                            <h3 className="text-sm font-bold text-white uppercase tracking-wider flex items-center gap-2">
                                <Layers className="h-4 w-4 text-amber-400" /> Photos by Category
                            </h3>
                            <div className="space-y-2.5">
                                {Object.entries(stats.photos_by_category || {}).map(([cat, count]) => (
                                    <div key={cat} className="flex items-center justify-between text-xs border-b border-zinc-800/60 pb-2">
                                        <span className="text-zinc-300 font-medium">{cat}</span>
                                        <span className="px-2 py-0.5 rounded bg-zinc-800 text-amber-400 font-mono font-bold">{count}</span>
                                    </div>
                                ))}
                            </div>
                        </div>

                        {/* Recent Activity Audit Logs */}
                        <div className="rounded-2xl border border-zinc-800 bg-zinc-900/80 p-6 space-y-4">
                            <h3 className="text-sm font-bold text-white uppercase tracking-wider flex items-center gap-2">
                                <Activity className="h-4 w-4 text-amber-400" /> Upload Activity Audit Log
                            </h3>
                            <div className="space-y-3 max-h-72 overflow-y-auto pr-1">
                                {(stats.activity_logs || []).map((log) => (
                                    <div key={log.id} className="p-3 rounded-xl bg-zinc-950 border border-zinc-800 text-xs space-y-1">
                                        <div className="flex items-center justify-between">
                                            <span className="font-bold text-amber-400">{log.user_name} ({log.user_role})</span>
                                            <span className="text-[10px] text-zinc-500">{new Date(log.timestamp).toLocaleTimeString()}</span>
                                        </div>
                                        <p className="text-zinc-300 text-[11px]">{log.details}</p>
                                    </div>
                                ))}
                            </div>
                        </div>
                    </div>
                </div>
            )}

            {/* FULL-SCREEN PHOTO INSPECTOR MODAL */}
            {selectedPhoto && (
                <div className="fixed inset-0 z-50 bg-black/90 backdrop-blur-md flex items-center justify-center p-4 md:p-8">
                    <div className="relative w-full max-w-5xl bg-zinc-900 border border-zinc-800 rounded-2xl overflow-hidden shadow-2xl flex flex-col md:flex-row max-h-[90vh]">
                        {/* Close button */}
                        <button
                            onClick={() => setSelectedPhoto(null)}
                            className="absolute top-4 right-4 z-10 p-2 rounded-xl bg-black/60 text-zinc-400 hover:text-white"
                        >
                            <X className="h-5 w-5" />
                        </button>

                        {/* Left Side: High Res Image View */}
                        <div className="w-full md:w-3/5 bg-black flex items-center justify-center p-4">
                            <img
                                src={selectedPhoto.file_url}
                                alt={selectedPhoto.caption}
                                className="max-h-[75vh] w-auto object-contain rounded-lg shadow-xl"
                                onError={(e) => { e.target.src = '/1.webp'; }}
                            />
                        </div>

                        {/* Right Side: Metadata Panel & Role Actions */}
                        <div className="w-full md:w-2/5 p-6 overflow-y-auto space-y-5 flex flex-col justify-between bg-zinc-900">
                            <div className="space-y-4">
                                <div className="flex items-center justify-between gap-2">
                                    <span className={`px-2.5 py-1 rounded-md text-[10px] font-extrabold uppercase tracking-wider border ${CATEGORY_COLORS[selectedPhoto.category] || CATEGORY_COLORS['General']}`}>
                                        {selectedPhoto.category}
                                    </span>
                                    <span className="text-[10px] text-zinc-500 font-mono">
                                        ID: {selectedPhoto.photo_id}
                                    </span>
                                </div>

                                {isEditing ? (
                                    <div className="space-y-3">
                                        <label className="text-xs font-bold text-amber-400 uppercase">Edit Caption</label>
                                        <textarea
                                            rows={3}
                                            value={editCaption}
                                            onChange={(e) => setEditCaption(e.target.value)}
                                            className="w-full rounded-xl bg-zinc-950 border border-zinc-800 p-2.5 text-xs text-white"
                                        />

                                        <label className="text-xs font-bold text-amber-400 uppercase">Location</label>
                                        <input
                                            type="text"
                                            value={editLocation}
                                            onChange={(e) => setEditLocation(e.target.value)}
                                            className="w-full rounded-xl bg-zinc-950 border border-zinc-800 p-2 text-xs text-white"
                                        />

                                        {/* QA Remarks input for QA/QC Engineers */}
                                        {(currentUserRole === 'QA/QC ENGINEER' || currentUserRole === 'PROJECT DIRECTOR') && (
                                            <div>
                                                <label className="text-xs font-bold text-emerald-400 uppercase">QA Remarks</label>
                                                <textarea
                                                    rows={2}
                                                    value={editQaRemarks}
                                                    onChange={(e) => setEditQaRemarks(e.target.value)}
                                                    className="w-full rounded-xl bg-zinc-950 border border-zinc-800 p-2 text-xs text-white"
                                                />
                                            </div>
                                        )}

                                        {/* Commissioning Notes input for Commissioning Engineers */}
                                        {(currentUserRole === 'COMMISSIONING ENGINEER' || currentUserRole === 'PROJECT DIRECTOR') && (
                                            <div>
                                                <label className="text-xs font-bold text-cyan-400 uppercase">Commissioning Notes</label>
                                                <textarea
                                                    rows={2}
                                                    value={editCommissioningNotes}
                                                    onChange={(e) => setEditCommissioningNotes(e.target.value)}
                                                    className="w-full rounded-xl bg-zinc-950 border border-zinc-800 p-2 text-xs text-white"
                                                />
                                            </div>
                                        )}

                                        <button
                                            onClick={handleSaveMetadata}
                                            className="w-full py-2 rounded-xl bg-amber-500 text-zinc-950 font-bold text-xs uppercase"
                                        >
                                            Save Changes
                                        </button>
                                    </div>
                                ) : (
                                    <>
                                        <h3 className="text-sm font-bold text-white leading-relaxed">
                                            {selectedPhoto.caption}
                                        </h3>

                                        <div className="space-y-2 text-xs pt-2 border-t border-zinc-800">
                                            <div className="flex items-center justify-between text-zinc-400">
                                                <span className="flex items-center gap-1.5"><User className="h-3.5 w-3.5 text-zinc-500" /> Uploader:</span>
                                                <span className="text-white font-medium">{selectedPhoto.uploaded_by}</span>
                                            </div>

                                            <div className="flex items-center justify-between text-zinc-400">
                                                <span className="flex items-center gap-1.5"><Briefcase className="h-3.5 w-3.5 text-zinc-500" /> User Role:</span>
                                                <span className="text-amber-400 font-semibold">{selectedPhoto.user_role}</span>
                                            </div>

                                            <div className="flex items-center justify-between text-zinc-400">
                                                <span className="flex items-center gap-1.5"><MapPin className="h-3.5 w-3.5 text-zinc-500" /> Location:</span>
                                                <span className="text-white">{selectedPhoto.location}</span>
                                            </div>

                                            <div className="flex items-center justify-between text-zinc-400">
                                                <span className="flex items-center gap-1.5"><Calendar className="h-3.5 w-3.5 text-zinc-500" /> Upload Time:</span>
                                                <span className="text-zinc-300">{new Date(selectedPhoto.upload_timestamp).toLocaleString()}</span>
                                            </div>

                                            {selectedPhoto.equipment_name && (
                                                <div className="flex items-center justify-between text-zinc-400">
                                                    <span className="flex items-center gap-1.5"><Wrench className="h-3.5 w-3.5 text-zinc-500" /> Equipment:</span>
                                                    <span className="text-cyan-400 font-mono">{selectedPhoto.equipment_name}</span>
                                                </div>
                                            )}
                                        </div>

                                        {/* QA Remarks Card */}
                                        {selectedPhoto.qa_remarks && (
                                            <div className="p-3 rounded-xl bg-emerald-500/10 border border-emerald-500/30 text-xs space-y-1">
                                                <div className="font-bold text-emerald-400 flex items-center gap-1.5">
                                                    <ShieldCheck className="h-4 w-4" /> QA/QC Remarks
                                                </div>
                                                <p className="text-zinc-300">{selectedPhoto.qa_remarks}</p>
                                            </div>
                                        )}

                                        {/* Commissioning Notes Card */}
                                        {selectedPhoto.commissioning_notes && (
                                            <div className="p-3 rounded-xl bg-indigo-500/10 border border-indigo-500/30 text-xs space-y-1">
                                                <div className="font-bold text-indigo-400 flex items-center gap-1.5">
                                                    <FileText className="h-4 w-4" /> Commissioning Notes
                                                </div>
                                                <p className="text-zinc-300">{selectedPhoto.commissioning_notes}</p>
                                            </div>
                                        )}
                                    </>
                                )}
                            </div>

                            {/* Action Buttons */}
                            <div className="pt-4 border-t border-zinc-800 space-y-2">
                                <div className="flex items-center gap-2">
                                    <button
                                        onClick={() => setIsEditing(!isEditing)}
                                        className="flex-1 py-2 rounded-xl bg-zinc-800 hover:bg-zinc-700 text-white font-bold text-xs uppercase flex items-center justify-center gap-1.5"
                                    >
                                        <Edit3 className="h-3.5 w-3.5" /> {isEditing ? 'Cancel Edit' : 'Edit Metadata'}
                                    </button>

                                    {/* Role-Aware Delete Button */}
                                    {canDeletePhoto(selectedPhoto) && (
                                        <button
                                            onClick={() => handleDeletePhoto(selectedPhoto.photo_id)}
                                            className="px-4 py-2 rounded-xl bg-rose-500/20 hover:bg-rose-500/30 text-rose-400 font-bold text-xs uppercase flex items-center gap-1.5 border border-rose-500/30"
                                        >
                                            <Trash2 className="h-3.5 w-3.5" /> Delete
                                        </button>
                                    )}
                                </div>
                            </div>
                        </div>
                    </div>
                </div>
            )}
        </div>
    );
}
