import React, { useState, useEffect, useMemo } from 'react';
import { BookOpen, FileText, Presentation, Download, ExternalLink, Eye, Printer, RefreshCw, ClipboardList } from 'lucide-react';
import { toast } from 'react-hot-toast';

const IpcKitapcikSunum = ({ selectedWorkYear, activeSystemYear, canViewAllDocs = true }) => {
  const [activeTab, setActiveTab] = useState('ipc'); // 'ipc' | 'sube'
  const [subeKitapcikFormat, setSubeKitapcikFormat] = useState('A5/2'); // 'A5/2' | 'A6/2'
  const [docMeta, setDocMeta] = useState({ activeYear: 2026, year: 2026, docsYear: 2026, updatedAt: null });
  const [selectedId, setSelectedId] = useState('el-kitabi');
  const [pptxPdfAvailable, setPptxPdfAvailable] = useState(false);
  const [isRegenerating, setIsRegenerating] = useState(false);
  const isLocalhost = typeof window !== 'undefined' && (window.location.hostname === 'localhost' || window.location.hostname === '127.0.0.1');

  const isArchiveView = Boolean(selectedWorkYear && activeSystemYear && selectedWorkYear !== activeSystemYear);
  const basePath = isArchiveView ? `/dokumanlar/arsiv/${selectedWorkYear}` : '/dokumanlar';

  useEffect(() => {
    fetch(`/dokumanlar/meta.json?t=${Date.now()}`)
      .then((res) => (res.ok ? res.json() : null))
      .then((data) => {
        if (data?.year || data?.activeYear) setDocMeta(data);
      })
      .catch(() => {});

    fetch(`${basePath}/IPC_El_Kitabi_Sunumu.pdf`, { method: 'HEAD' })
      .then((res) => {
        const ct = res.headers.get('content-type') || '';
        setPptxPdfAvailable(res.ok && ct.includes('pdf'));
      })
      .catch(() => setPptxPdfAvailable(false));
  }, [basePath]);

  const versionTag = docMeta.updatedAt ? `?v=${encodeURIComponent(docMeta.updatedAt)}` : '';
  const activeYear = selectedWorkYear || docMeta.docsYear || docMeta.year || 2026;

  const ipcDocuments = useMemo(() => [
    {
      id: 'el-kitabi',
      title: `${activeYear} İPC El Kitabı`,
      iconColor: '#0284c7',
      iconBg: '#e0f2fe',
      icon: BookOpen,
      previewUrl: `${basePath}/IPC_El_Kitabi.pdf${versionTag}`,
      downloadUrl: `${basePath}/IPC_El_Kitabi.pdf${versionTag}`,
      downloadName: `${activeYear}_IPC_El_Kitabi.pdf`,
    },
    {
      id: 'kitapcik',
      title: `${activeYear} İPC Kitapçığı`,
      iconColor: '#059669',
      iconBg: '#d1fae5',
      icon: Printer,
      previewUrl: `${basePath}/IPC_Kitapcigi.pdf${versionTag}`,
      downloadUrl: `${basePath}/IPC_Kitapcigi.pdf${versionTag}`,
      downloadName: `${activeYear}_IPC_Kitapcigi.pdf`,
    },
    {
      id: 'sunum',
      title: `${activeYear} İPC El Kitabı Sunumu`,
      iconColor: '#c2410c',
      iconBg: '#ffedd5',
      icon: Presentation,
      previewUrl: `${basePath}/IPC_El_Kitabi_Sunumu.pdf${versionTag}`,
      downloadUrl: `${basePath}/IPC_El_Kitabi_Sunumu.pptx${versionTag}`,
      downloadName: `${activeYear}_IPC_El_Kitabi_Sunumu.pptx`,
      isPresentation: true,
    },
  ], [activeYear, basePath, versionTag]);

  const subeDocuments = useMemo(() => [
    {
      id: 'sube-el-kitabi',
      title: 'Şube İşlemleri El Kitabı',
      iconColor: '#7c3aed',
      iconBg: '#f3e8ff',
      icon: ClipboardList,
      previewUrl: `/dokumanlar/Sube_Islemleri_El_Kitabi.pdf`,
      downloadUrl: `/dokumanlar/Sube_Islemleri_El_Kitabi.pdf`,
      downloadName: 'Sube_Islemleri_El_Kitabi.pdf',
    },
    {
      id: 'sube-kitapcik',
      title: 'Şube İşlemleri Kitapçığı',
      iconColor: '#059669',
      iconBg: '#d1fae5',
      icon: Printer,
      previewUrl: `/dokumanlar/${subeKitapcikFormat === 'A6/2' ? 'Sube_Islemleri_Kitapcigi_A6_2.pdf' : 'Sube_Islemleri_Kitapcigi.pdf'}`,
      downloadUrl: `/dokumanlar/${subeKitapcikFormat === 'A6/2' ? 'Sube_Islemleri_Kitapcigi_A6_2.pdf' : 'Sube_Islemleri_Kitapcigi.pdf'}`,
      downloadName: `Sube_Islemleri_Kitapcigi_${subeKitapcikFormat === 'A6/2' ? 'A6_2' : 'A5_2'}.pdf`,
    },
    {
      id: 'sube-sunum',
      title: 'Şube İşlemleri Sunumu',
      iconColor: '#c2410c',
      iconBg: '#ffedd5',
      icon: Presentation,
      previewUrl: `/dokumanlar/Sube_Islemleri_Sunumu.pdf`,
      downloadUrl: `/dokumanlar/Sube_Islemleri_Sunumu.pptx`,
      downloadName: 'Sube_Islemleri_Sunumu.pptx',
      isPresentation: true,
      alwaysPreviewPdf: true,
    },
  ], [subeKitapcikFormat]);

  const currentTabAllDocs = activeTab === 'ipc' ? ipcDocuments : subeDocuments;

  const documents = useMemo(() => {
    if (canViewAllDocs) return currentTabAllDocs;
    return [currentTabAllDocs[0]];
  }, [currentTabAllDocs, canViewAllDocs]);

  const handleTabChange = (tab) => {
    setActiveTab(tab);
    setSelectedId(tab === 'ipc' ? 'el-kitabi' : 'sube-el-kitabi');
  };

  const selectedDoc = documents.find((d) => d.id === selectedId) || documents[0];
  const canPreviewSelected = !selectedDoc.isPresentation || selectedDoc.alwaysPreviewPdf || pptxPdfAvailable;

  const handleRegenerateFromData = async () => {
    if (!window.confirm(`${activeYear} yılı güncel İPC Cetveli kayıtlarından İPC El Kitabı, İPC Kitapçığı ve Sunum yeniden üretilecek (mevcut dosyalar otomatik yedeklenir). Onaylıyor musunuz?`)) {
      return;
    }
    setIsRegenerating(true);
    const tId = toast.loading('Kitapçıklar ve sunum güncel verilerden üretiliyor...');
    try {
      const res = await fetch('/api/regenerate-booklets', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ year: activeYear }),
      });
      const data = await res.json();
      if (data.success) {
        setDocMeta((prev) => ({ ...prev, updatedAt: new Date().toISOString() }));
        toast.success(`Tamamlandı! ${data.recordCount} kayıtla kitapçıklar ve sunum yenilendi.`, { id: tId });
      } else {
        toast.error('Üretim hatası: ' + (data.error || 'Bilinmeyen hata'), { id: tId });
      }
    } catch (err) {
      toast.error('Bağlantı hatası: ' + err.message, { id: tId });
    } finally {
      setIsRegenerating(false);
    }
  };

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '20px', maxWidth: '1440px', margin: '0 auto' }}>
      {/* Üst Başlık ve Sekmeler */}
      <div style={{ background: 'white', borderRadius: '16px', padding: '18px 24px', border: '1px solid #e2e8f0', boxShadow: '0 2px 6px rgba(0,0,0,0.04)', display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '12px' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '10px', flexWrap: 'wrap' }}>
          <button
            onClick={() => handleTabChange('ipc')}
            style={{
              display: 'inline-flex', alignItems: 'center', gap: '8px',
              padding: '10px 18px', borderRadius: '10px', border: 'none',
              background: activeTab === 'ipc' ? '#1d4ed8' : '#f1f5f9',
              color: activeTab === 'ipc' ? 'white' : '#334155',
              fontWeight: '700', fontSize: '14px', cursor: 'pointer'
            }}
          >
            <BookOpen size={17} />
            {canViewAllDocs ? `${activeYear} İPC El Kitabı ve Sunum` : `${activeYear} İPC El Kitabı`}
          </button>

          <button
            onClick={() => handleTabChange('sube')}
            style={{
              display: 'inline-flex', alignItems: 'center', gap: '8px',
              padding: '10px 18px', borderRadius: '10px', border: 'none',
              background: activeTab === 'sube' ? '#6d28d9' : '#f1f5f9',
              color: activeTab === 'sube' ? 'white' : '#334155',
              fontWeight: '700', fontSize: '14px', cursor: 'pointer'
            }}
          >
            <ClipboardList size={17} />
            {canViewAllDocs ? 'Şube İşlemleri El Kitabı ve Sunum' : 'Şube İşlemleri El Kitabı'}
          </button>
        </div>

        {activeTab === 'ipc' && canViewAllDocs && isLocalhost && !isArchiveView && (
          <button
            onClick={handleRegenerateFromData}
            disabled={isRegenerating}
            style={{
              display: 'inline-flex', alignItems: 'center', gap: '8px',
              padding: '9px 16px', borderRadius: '10px', border: '1px solid #bfdbfe',
              background: isRegenerating ? '#f1f5f9' : '#eff6ff',
              color: '#1d4ed8', fontWeight: '600', fontSize: '13px',
              cursor: isRegenerating ? 'wait' : 'pointer'
            }}
          >
            <RefreshCw size={15} />
            {isRegenerating ? 'Üretiliyor...' : 'Güncel Veriden Yeniden Üret'}
          </button>
        )}
      </div>

      {/* 3 Sade Kart (sadece tüm belgelere yetkisi olanlara) */}
      {documents.length > 1 && (
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(280px, 1fr))', gap: '16px' }}>
          {documents.map((doc) => {
            const IconComp = doc.icon;
            const isSelected = selectedDoc.id === doc.id;
            const docCanPreview = !doc.isPresentation || doc.alwaysPreviewPdf || pptxPdfAvailable;
            return (
              <div
                key={doc.id}
                onClick={() => setSelectedId(doc.id)}
                style={{
                  background: 'white',
                  borderRadius: '14px',
                  padding: '18px 20px',
                  border: isSelected ? '2px solid #2563eb' : '1px solid #e2e8f0',
                  boxShadow: isSelected ? '0 8px 20px rgba(37, 99, 235, 0.12)' : '0 2px 6px rgba(0,0,0,0.04)',
                  cursor: 'pointer',
                  transition: 'all 0.2s',
                  display: 'flex',
                  flexDirection: 'column',
                  gap: '14px',
                }}
              >
                <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
                  <div style={{ width: '38px', height: '38px', borderRadius: '10px', background: doc.iconBg, color: doc.iconColor, display: 'flex', alignItems: 'center', justifyContent: 'center', flexShrink: 0 }}>
                    <IconComp size={20} />
                  </div>
                  <h3 style={{ margin: 0, fontSize: '15.5px', color: '#0f172a', flex: 1 }}>{doc.title}</h3>
                  {activeTab === 'sube' && doc.id === 'sube-kitapcik' && (
                    <div
                      onClick={(e) => e.stopPropagation()}
                      style={{ display: 'inline-flex', background: '#f1f5f9', borderRadius: '8px', padding: '2px', border: '1px solid #cbd5e1', gap: '2px' }}
                    >
                      {['A5/2', 'A6/2'].map((fmt) => (
                        <button
                          key={fmt}
                          type="button"
                          onClick={() => {
                            setSubeKitapcikFormat(fmt);
                            setSelectedId('sube-kitapcik');
                          }}
                          style={{
                            padding: '4px 8px',
                            borderRadius: '6px',
                            border: 'none',
                            fontSize: '11.5px',
                            fontWeight: '700',
                            cursor: 'pointer',
                            background: subeKitapcikFormat === fmt ? '#059669' : 'transparent',
                            color: subeKitapcikFormat === fmt ? 'white' : '#475569',
                          }}
                        >
                          {fmt}
                        </button>
                      ))}
                    </div>
                  )}
                </div>

                <div style={{ display: 'flex', gap: '8px' }} onClick={(e) => e.stopPropagation()}>
                  {docCanPreview && (
                    <button
                      onClick={() => setSelectedId(doc.id)}
                      style={{
                        flex: 1, display: 'inline-flex', alignItems: 'center', justifyContent: 'center', gap: '6px',
                        padding: '8px 12px', borderRadius: '8px', border: 'none',
                        background: isSelected ? '#2563eb' : '#eff6ff',
                        color: isSelected ? 'white' : '#1d4ed8',
                        fontWeight: '600', fontSize: '13px', cursor: 'pointer'
                      }}
                    >
                      <Eye size={14} /> Ekranda Aç
                    </button>
                  )}

                  <a
                    href={doc.downloadUrl}
                    download={doc.downloadName}
                    style={{
                      flex: 1, display: 'inline-flex', alignItems: 'center', justifyContent: 'center', gap: '6px',
                      padding: '8px 12px', borderRadius: '8px',
                      background: '#f8fafc',
                      border: '1px solid #cbd5e1',
                      color: '#334155',
                      fontWeight: '600', fontSize: '13px', textDecoration: 'none'
                    }}
                  >
                    <Download size={14} /> İndir
                  </a>
                </div>
              </div>
            );
          })}
        </div>
      )}

      {/* Gömülü Görüntüleyici */}
      <div style={{ background: 'white', borderRadius: '16px', border: '1px solid #e2e8f0', boxShadow: '0 4px 12px rgba(0,0,0,0.05)', overflow: 'hidden', display: 'flex', flexDirection: 'column' }}>
        <div style={{ padding: '14px 20px', background: '#f8fafc', borderBottom: '1px solid #e2e8f0', display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '10px' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '8px', fontWeight: '700', fontSize: '14px', color: '#1e293b' }}>
            <FileText size={16} color="#2563eb" />
            {selectedDoc.title}
          </div>
          <div style={{ display: 'flex', gap: '8px' }}>
            {canPreviewSelected && (
              <a
                href={selectedDoc.previewUrl}
                target="_blank"
                rel="noopener noreferrer"
                style={{
                  display: 'inline-flex', alignItems: 'center', gap: '6px',
                  padding: '7px 12px', borderRadius: '8px', background: 'white',
                  border: '1px solid #cbd5e1', color: '#334155', fontSize: '12.5px',
                  fontWeight: '600', textDecoration: 'none'
                }}
              >
                <ExternalLink size={14} /> Tam Ekran / Yeni Sekme
              </a>
            )}
            <a
              href={selectedDoc.downloadUrl}
              download={selectedDoc.downloadName}
              style={{
                display: 'inline-flex', alignItems: 'center', gap: '6px',
                padding: '7px 14px', borderRadius: '8px', background: '#2563eb',
                color: 'white', fontSize: '12.5px', fontWeight: '600', textDecoration: 'none'
              }}
            >
              <Download size={14} /> İndir
            </a>
          </div>
        </div>

        {canPreviewSelected ? (
          <iframe
            key={selectedDoc.previewUrl}
            src={selectedDoc.previewUrl}
            title={selectedDoc.title}
            style={{ width: '100%', height: '78vh', minHeight: '620px', border: 'none', background: '#525659' }}
          />
        ) : (
          <div style={{ padding: '60px 24px', textAlign: 'center', display: 'flex', flexDirection: 'column', alignItems: 'center', gap: '14px', background: '#fff7ed' }}>
            <div style={{ width: '64px', height: '64px', borderRadius: '16px', background: '#ffedd5', color: '#c2410c', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
              <Presentation size={32} />
            </div>
            <h3 style={{ margin: 0, fontSize: '18px', color: '#0f172a' }}>{selectedDoc.title}</h3>
            <a
              href={selectedDoc.downloadUrl}
              download={selectedDoc.downloadName}
              style={{
                display: 'inline-flex', alignItems: 'center', gap: '8px',
                padding: '12px 24px', borderRadius: '10px', background: '#c2410c',
                color: 'white', fontWeight: '700', fontSize: '14px', textDecoration: 'none',
                boxShadow: '0 4px 12px rgba(194, 65, 12, 0.25)'
              }}
            >
              <Download size={18} /> Sunumu İndir
            </a>
          </div>
        )}
      </div>
    </div>
  );
};

export default IpcKitapcikSunum;
