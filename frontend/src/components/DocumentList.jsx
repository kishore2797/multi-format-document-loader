import { FileText, Clock, CheckCircle2, XCircle, AlertCircle, Trash2, RotateCcw, Eye } from 'lucide-react';

const STATUS_CONFIG = {
  uploaded: { icon: Clock, color: 'text-yellow-500', bg: 'bg-yellow-50', label: 'Uploaded' },
  validating: { icon: Clock, color: 'text-blue-500', bg: 'bg-blue-50', label: 'Validating' },
  parsing: { icon: Clock, color: 'text-blue-500', bg: 'bg-blue-50', label: 'Parsing' },
  chunking: { icon: Clock, color: 'text-blue-500', bg: 'bg-blue-50', label: 'Chunking' },
  ready: { icon: CheckCircle2, color: 'text-green-600', bg: 'bg-green-50', label: 'Ready' },
  failed: { icon: XCircle, color: 'text-red-500', bg: 'bg-red-50', label: 'Failed' },
};

const FORMAT_COLORS = {
  pdf: 'bg-red-100 text-red-700',
  docx: 'bg-blue-100 text-blue-700',
  txt: 'bg-gray-100 text-gray-700',
  md: 'bg-purple-100 text-purple-700',
};

export default function DocumentList({ documents, onView, onDelete, onRetry }) {
  if (!documents || documents.length === 0) {
    return (
      <div className="text-center py-16">
        <FileText className="mx-auto h-16 w-16 text-gray-300 mb-4" />
        <p className="text-gray-500 text-lg">No documents yet</p>
        <p className="text-gray-400 text-sm mt-1">Upload files to get started</p>
      </div>
    );
  }

  const formatSize = (bytes) => {
    if (!bytes) return '—';
    if (bytes < 1024) return bytes + ' B';
    if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(1) + ' KB';
    return (bytes / (1024 * 1024)).toFixed(1) + ' MB';
  };

  const formatDate = (iso) => {
    if (!iso) return '—';
    const d = new Date(iso);
    return d.toLocaleDateString('en-IN', { day: 'numeric', month: 'short', hour: '2-digit', minute: '2-digit' });
  };

  return (
    <div className="space-y-3">
      {documents.map((doc) => {
        const statusConf = STATUS_CONFIG[doc.status] || STATUS_CONFIG.uploaded;
        const StatusIcon = statusConf.icon;
        const formatColor = FORMAT_COLORS[doc.format] || FORMAT_COLORS.txt;

        return (
          <div
            key={doc.document_id}
            className="bg-white rounded-xl border border-gray-200 p-4 hover:shadow-md transition-shadow"
          >
            <div className="flex items-start justify-between">
              <div className="flex items-start gap-3 flex-1 min-w-0">
                <div className={`p-2 rounded-lg ${statusConf.bg}`}>
                  <StatusIcon className={`h-5 w-5 ${statusConf.color}`} />
                </div>
                <div className="flex-1 min-w-0">
                  <div className="flex items-center gap-2 flex-wrap">
                    <h3 className="text-sm font-semibold text-gray-800 truncate">{doc.filename}</h3>
                    <span className={`text-xs font-medium px-2 py-0.5 rounded-full ${formatColor}`}>
                      {doc.format.toUpperCase()}
                    </span>
                    <span className={`text-xs font-medium px-2 py-0.5 rounded-full ${statusConf.bg} ${statusConf.color}`}>
                      {statusConf.label}
                    </span>
                  </div>
                  <div className="flex items-center gap-4 mt-1 text-xs text-gray-500">
                    <span>{formatSize(doc.metadata?.file_size)}</span>
                    {doc.metadata?.word_count > 0 && <span>{doc.metadata.word_count.toLocaleString()} words</span>}
                    {doc.chunks?.length > 0 && <span>{doc.chunks.length} chunks</span>}
                    <span>{formatDate(doc.created_at)}</span>
                  </div>
                  {doc.error && (
                    <div className="flex items-center gap-1 mt-2 text-xs text-red-600">
                      <AlertCircle className="h-3.5 w-3.5 flex-shrink-0" />
                      <span className="truncate">{doc.error}</span>
                    </div>
                  )}
                  {doc.parsing && doc.parsing.warnings?.length > 0 && (
                    <div className="mt-1 text-xs text-amber-600">
                      {doc.parsing.warnings.length} warning(s)
                    </div>
                  )}
                </div>
              </div>

              <div className="flex items-center gap-1 ml-3 flex-shrink-0">
                {doc.status === 'ready' && (
                  <button
                    onClick={() => onView(doc.document_id)}
                    className="p-2 hover:bg-gray-100 rounded-lg transition-colors"
                    title="View document"
                  >
                    <Eye className="h-4 w-4 text-gray-500" />
                  </button>
                )}
                {doc.status === 'failed' && (
                  <button
                    onClick={() => onRetry(doc.document_id)}
                    className="p-2 hover:bg-blue-50 rounded-lg transition-colors"
                    title="Retry parsing"
                  >
                    <RotateCcw className="h-4 w-4 text-blue-500" />
                  </button>
                )}
                <button
                  onClick={() => onDelete(doc.document_id)}
                  className="p-2 hover:bg-red-50 rounded-lg transition-colors"
                  title="Delete document"
                >
                  <Trash2 className="h-4 w-4 text-red-400" />
                </button>
              </div>
            </div>
          </div>
        );
      })}
    </div>
  );
}
