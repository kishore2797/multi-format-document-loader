import { useState, useEffect, useCallback } from 'react';
import { FileText, Filter } from 'lucide-react';
import UploadZone from './components/UploadZone';
import DocumentList from './components/DocumentList';
import DocumentViewer from './components/DocumentViewer';
import HealthPanel from './components/HealthPanel';
import {
  uploadDocument,
  uploadBatch,
  listDocuments,
  getDocument,
  deleteDocument,
  retryDocument,
} from './api';

const STATUS_FILTERS = [
  { value: '', label: 'All' },
  { value: 'ready', label: 'Ready' },
  { value: 'failed', label: 'Failed' },
  { value: 'parsing', label: 'Processing' },
];

function App() {
  const [documents, setDocuments] = useState([]);
  const [selectedDoc, setSelectedDoc] = useState(null);
  const [isUploading, setIsUploading] = useState(false);
  const [statusFilter, setStatusFilter] = useState('');
  const [error, setError] = useState(null);

  const fetchDocuments = useCallback(async () => {
    try {
      const data = await listDocuments(statusFilter || null);
      setDocuments(data.documents);
      setError(null);
    } catch (err) {
      setError('Failed to load documents. Is the backend running on port 8000?');
    }
  }, [statusFilter]);

  useEffect(() => {
    fetchDocuments();
  }, [fetchDocuments]);

  const handleUpload = async (files, settings) => {
    setIsUploading(true);
    setError(null);
    try {
      if (files.length === 1) {
        await uploadDocument(files[0], settings);
      } else {
        await uploadBatch(files, settings);
      }
      await fetchDocuments();
    } catch (err) {
      const msg = err.response?.data?.detail || err.message || 'Upload failed';
      setError(msg);
    }
    setIsUploading(false);
  };

  const handleView = async (documentId) => {
    try {
      const doc = await getDocument(documentId);
      setSelectedDoc(doc);
    } catch (err) {
      setError('Failed to load document details');
    }
  };

  const handleDelete = async (documentId) => {
    try {
      await deleteDocument(documentId);
      await fetchDocuments();
      if (selectedDoc?.document_id === documentId) {
        setSelectedDoc(null);
      }
    } catch (err) {
      setError('Failed to delete document');
    }
  };

  const handleRetry = async (documentId) => {
    try {
      await retryDocument(documentId);
      await fetchDocuments();
    } catch (err) {
      setError('Retry failed');
    }
  };

  const stats = {
    total: documents.length,
    ready: documents.filter((d) => d.status === 'ready').length,
    failed: documents.filter((d) => d.status === 'failed').length,
    totalChunks: documents.reduce((sum, d) => sum + (d.chunks?.length || 0), 0),
  };

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <header className="bg-white border-b border-gray-200">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-4">
          <div className="flex items-center gap-3">
            <div className="p-2 bg-indigo-100 rounded-xl">
              <FileText className="h-6 w-6 text-indigo-600" />
            </div>
            <div>
              <h1 className="text-xl font-bold text-gray-900">Multi-Format Document Loader</h1>
              <p className="text-sm text-gray-500">Upload & parse PDF, DOCX, TXT, Markdown with smart chunking</p>
            </div>
          </div>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Error Banner */}
        {error && (
          <div className="mb-6 bg-red-50 border border-red-200 rounded-xl p-4 flex items-center justify-between">
            <p className="text-sm text-red-700">{error}</p>
            <button onClick={() => setError(null)} className="text-red-500 hover:text-red-700 text-sm font-medium">
              Dismiss
            </button>
          </div>
        )}

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
          {/* Left Column: Upload + Health */}
          <div className="lg:col-span-1 space-y-6">
            <div className="bg-white rounded-xl border border-gray-200 p-5">
              <h2 className="text-sm font-semibold text-gray-800 mb-4">Upload Documents</h2>
              <UploadZone onUpload={handleUpload} isUploading={isUploading} />
            </div>

            <HealthPanel />

            {/* Stats */}
            <div className="bg-white rounded-xl border border-gray-200 p-5">
              <h3 className="text-sm font-semibold text-gray-800 mb-3">Statistics</h3>
              <div className="grid grid-cols-2 gap-3">
                <div className="bg-gray-50 rounded-lg p-3 text-center">
                  <p className="text-2xl font-bold text-gray-800">{stats.total}</p>
                  <p className="text-xs text-gray-500">Documents</p>
                </div>
                <div className="bg-green-50 rounded-lg p-3 text-center">
                  <p className="text-2xl font-bold text-green-700">{stats.ready}</p>
                  <p className="text-xs text-gray-500">Ready</p>
                </div>
                <div className="bg-red-50 rounded-lg p-3 text-center">
                  <p className="text-2xl font-bold text-red-600">{stats.failed}</p>
                  <p className="text-xs text-gray-500">Failed</p>
                </div>
                <div className="bg-indigo-50 rounded-lg p-3 text-center">
                  <p className="text-2xl font-bold text-indigo-700">{stats.totalChunks}</p>
                  <p className="text-xs text-gray-500">Chunks</p>
                </div>
              </div>
            </div>
          </div>

          {/* Right Column: Document List */}
          <div className="lg:col-span-2">
            <div className="bg-white rounded-xl border border-gray-200 p-5">
              <div className="flex items-center justify-between mb-4">
                <h2 className="text-sm font-semibold text-gray-800">Documents</h2>
                <div className="flex items-center gap-2">
                  <Filter className="h-4 w-4 text-gray-400" />
                  <div className="flex bg-gray-100 rounded-lg p-0.5">
                    {STATUS_FILTERS.map((f) => (
                      <button
                        key={f.value}
                        onClick={() => setStatusFilter(f.value)}
                        className={`px-3 py-1 text-xs font-medium rounded-md transition-colors ${
                          statusFilter === f.value
                            ? 'bg-white text-gray-800 shadow-sm'
                            : 'text-gray-500 hover:text-gray-700'
                        }`}
                      >
                        {f.label}
                      </button>
                    ))}
                  </div>
                </div>
              </div>
              <DocumentList
                documents={documents}
                onView={handleView}
                onDelete={handleDelete}
                onRetry={handleRetry}
              />
            </div>
          </div>
        </div>
      </main>

      {/* Document Viewer Modal */}
      {selectedDoc && <DocumentViewer document={selectedDoc} onClose={() => setSelectedDoc(null)} />}
    </div>
  );
}

export default App;
