import { useState } from 'react';
import { X, Download, FileText, Layers, BookOpen, Info, Copy, Check } from 'lucide-react';
import { exportDocument } from '../api';

const TABS = [
  { id: 'overview', label: 'Overview', icon: Info },
  { id: 'content', label: 'Full Text', icon: FileText },
  { id: 'sections', label: 'Sections', icon: BookOpen },
  { id: 'chunks', label: 'Chunks', icon: Layers },
];

export default function DocumentViewer({ document: doc, onClose }) {
  const [activeTab, setActiveTab] = useState('overview');
  const [copiedId, setCopiedId] = useState(null);
  const [exporting, setExporting] = useState(false);

  if (!doc) return null;

  const copyToClipboard = (text, id) => {
    navigator.clipboard.writeText(text);
    setCopiedId(id);
    setTimeout(() => setCopiedId(null), 2000);
  };

  const handleExport = async (format) => {
    setExporting(true);
    try {
      const data = await exportDocument(doc.document_id, format);
      const blob = new Blob(
        [typeof data === 'string' ? data : JSON.stringify(data, null, 2)],
        { type: 'text/plain' }
      );
      const url = URL.createObjectURL(blob);
      const a = window.document.createElement('a');
      a.href = url;
      a.download = `${doc.filename}.${format}`;
      a.click();
      URL.revokeObjectURL(url);
    } catch (err) {
      console.error('Export failed:', err);
    }
    setExporting(false);
  };

  return (
    <div className="fixed inset-0 bg-black/50 z-50 flex items-center justify-center p-4">
      <div className="bg-white rounded-2xl w-full max-w-4xl max-h-[90vh] flex flex-col shadow-2xl">
        {/* Header */}
        <div className="flex items-center justify-between px-6 py-4 border-b border-gray-200">
          <div className="flex items-center gap-3">
            <FileText className="h-6 w-6 text-indigo-600" />
            <div>
              <h2 className="text-lg font-semibold text-gray-800">{doc.filename}</h2>
              <p className="text-xs text-gray-500">
                {doc.format.toUpperCase()} — {doc.metadata?.word_count?.toLocaleString() || 0} words — {doc.chunks?.length || 0} chunks
              </p>
            </div>
          </div>
          <div className="flex items-center gap-2">
            <div className="flex items-center gap-1 border border-gray-200 rounded-lg p-1">
              <button
                onClick={() => handleExport('json')}
                disabled={exporting}
                className="text-xs px-2 py-1 hover:bg-gray-100 rounded transition-colors"
              >
                JSON
              </button>
              <button
                onClick={() => handleExport('text')}
                disabled={exporting}
                className="text-xs px-2 py-1 hover:bg-gray-100 rounded transition-colors"
              >
                TXT
              </button>
              <button
                onClick={() => handleExport('jsonl')}
                disabled={exporting}
                className="text-xs px-2 py-1 hover:bg-gray-100 rounded transition-colors"
              >
                JSONL
              </button>
            </div>
            <button onClick={onClose} className="p-2 hover:bg-gray-100 rounded-lg transition-colors">
              <X className="h-5 w-5 text-gray-500" />
            </button>
          </div>
        </div>

        {/* Tabs */}
        <div className="flex border-b border-gray-200 px-6">
          {TABS.map((tab) => {
            const Icon = tab.icon;
            return (
              <button
                key={tab.id}
                onClick={() => setActiveTab(tab.id)}
                className={`flex items-center gap-2 px-4 py-3 text-sm font-medium border-b-2 transition-colors ${
                  activeTab === tab.id
                    ? 'border-indigo-600 text-indigo-600'
                    : 'border-transparent text-gray-500 hover:text-gray-700'
                }`}
              >
                <Icon className="h-4 w-4" />
                {tab.label}
              </button>
            );
          })}
        </div>

        {/* Content */}
        <div className="flex-1 overflow-y-auto p-6">
          {activeTab === 'overview' && <OverviewTab doc={doc} />}
          {activeTab === 'content' && (
            <ContentTab text={doc.content?.full_text} onCopy={copyToClipboard} copiedId={copiedId} />
          )}
          {activeTab === 'sections' && <SectionsTab sections={doc.content?.sections} />}
          {activeTab === 'chunks' && (
            <ChunksTab chunks={doc.chunks} onCopy={copyToClipboard} copiedId={copiedId} />
          )}
        </div>
      </div>
    </div>
  );
}

function OverviewTab({ doc }) {
  const meta = doc.metadata || {};
  const parsing = doc.parsing || {};

  const fields = [
    { label: 'Title', value: meta.title },
    { label: 'Author', value: meta.author },
    { label: 'Created', value: meta.created_date },
    { label: 'Modified', value: meta.modified_date },
    { label: 'Pages', value: meta.page_count },
    { label: 'Words', value: meta.word_count?.toLocaleString() },
    { label: 'Characters', value: meta.char_count?.toLocaleString() },
    { label: 'Lines', value: meta.line_count?.toLocaleString() },
    { label: 'File Size', value: meta.file_size ? `${(meta.file_size / 1024).toFixed(1)} KB` : null },
    { label: 'Encoding', value: meta.encoding },
    { label: 'Parser', value: parsing.parser_used },
    { label: 'Fallback Used', value: parsing.fallback_used ? 'Yes' : 'No' },
    { label: 'Parse Time', value: parsing.processing_time_ms ? `${parsing.processing_time_ms}ms` : null },
    { label: 'Sections', value: doc.content?.sections?.length },
    { label: 'Chunks', value: doc.chunks?.length },
  ].filter((f) => f.value != null && f.value !== '');

  return (
    <div className="space-y-6">
      <div className="grid grid-cols-2 md:grid-cols-3 gap-4">
        {fields.map((field) => (
          <div key={field.label} className="bg-gray-50 rounded-lg p-3">
            <p className="text-xs text-gray-500 font-medium">{field.label}</p>
            <p className="text-sm text-gray-800 font-semibold mt-0.5">{field.value}</p>
          </div>
        ))}
      </div>

      {parsing.warnings?.length > 0 && (
        <div className="bg-amber-50 border border-amber-200 rounded-lg p-4">
          <p className="text-sm font-medium text-amber-800 mb-2">Warnings</p>
          <ul className="space-y-1">
            {parsing.warnings.map((w, i) => (
              <li key={i} className="text-sm text-amber-700">• {w}</li>
            ))}
          </ul>
        </div>
      )}
    </div>
  );
}

function ContentTab({ text, onCopy, copiedId }) {
  if (!text) return <p className="text-gray-500">No content available</p>;

  return (
    <div className="relative">
      <button
        onClick={() => onCopy(text, 'full-text')}
        className="absolute top-3 right-3 p-2 bg-white border border-gray-200 rounded-lg hover:bg-gray-50 transition-colors"
        title="Copy full text"
      >
        {copiedId === 'full-text' ? (
          <Check className="h-4 w-4 text-green-500" />
        ) : (
          <Copy className="h-4 w-4 text-gray-400" />
        )}
      </button>
      <pre className="bg-gray-50 rounded-xl p-5 text-sm text-gray-800 whitespace-pre-wrap font-mono leading-relaxed max-h-[60vh] overflow-y-auto">
        {text}
      </pre>
    </div>
  );
}

function SectionsTab({ sections }) {
  if (!sections || sections.length === 0) {
    return <p className="text-gray-500">No sections detected</p>;
  }

  return (
    <div className="space-y-3">
      {sections.map((section, i) => (
        <div key={i} className="border border-gray-200 rounded-lg overflow-hidden">
          <div className="bg-gray-50 px-4 py-2 flex items-center gap-3">
            <span className="text-xs font-mono bg-gray-200 text-gray-600 px-2 py-0.5 rounded">
              {section.section_type || 'body'}
            </span>
            {section.heading && (
              <span className="text-sm font-semibold text-gray-800">
                {'#'.repeat(section.level || 1)} {section.heading}
              </span>
            )}
          </div>
          <div className="px-4 py-3">
            <p className="text-sm text-gray-700 whitespace-pre-wrap line-clamp-6">{section.text}</p>
          </div>
        </div>
      ))}
    </div>
  );
}

function ChunksTab({ chunks, onCopy, copiedId }) {
  if (!chunks || chunks.length === 0) {
    return <p className="text-gray-500">No chunks available</p>;
  }

  return (
    <div className="space-y-3">
      {chunks.map((chunk, i) => (
        <div key={chunk.chunk_id} className="border border-gray-200 rounded-lg overflow-hidden">
          <div className="bg-gray-50 px-4 py-2 flex items-center justify-between">
            <div className="flex items-center gap-3 text-xs text-gray-500">
              <span className="font-mono font-semibold text-gray-700">Chunk {chunk.chunk_index}</span>
              <span>{chunk.char_count} chars</span>
              <span>~{chunk.token_count_estimate} tokens</span>
              {chunk.section_heading && (
                <span className="bg-indigo-50 text-indigo-600 px-2 py-0.5 rounded">{chunk.section_heading}</span>
              )}
            </div>
            <button
              onClick={() => onCopy(chunk.text, chunk.chunk_id)}
              className="p-1 hover:bg-gray-200 rounded transition-colors"
            >
              {copiedId === chunk.chunk_id ? (
                <Check className="h-3.5 w-3.5 text-green-500" />
              ) : (
                <Copy className="h-3.5 w-3.5 text-gray-400" />
              )}
            </button>
          </div>
          <div className="px-4 py-3">
            <p className="text-sm text-gray-700 whitespace-pre-wrap line-clamp-4">{chunk.text}</p>
          </div>
        </div>
      ))}
    </div>
  );
}
