import React, { useState, useEffect, useMemo } from 'react';
import { BookOpen, FileText, Presentation, Download, ExternalLink, Eye, Printer } from 'lucide-react';

const IpcKitapcikSunum = ({ selectedWorkYear, activeSystemYear }) => {
  const [docMeta, setDocMeta] = useState({ activeYear: 2026, year: 2026, docsYear: 2026, updatedAt: null });
  const [selectedId, setSelectedId] = useState('a6-dijital');
  const [pptxPdfAvailable, setPptxPdfAvailable] = useState(false);

  const isArchiveView = Boolean(selectedWorkYear && activeSystemYear && selectedWorkYear !== activeSystemYear);
  const basePath = isArchiveView ? `/dokumanlar/arsiv/${selectedWorkYear}` : '/dokumanlar';

  useEffect(() => {
    fetch(`/dokumanlar/meta.json?t=${Date.now()}`)
      .then((res) => (res.ok ? res.json() : null))
      .then((data) => {
        if (data?.year || data?.activeYear) setDocMeta(data);
      })
      .catch(() => {});

    fetch(`${basePath}/Sinop_2027_IPC_El_Kitabi_Sunum.pdf`, { method: 'HEAD' })
      .then((res) => {
        const ct = res.headers.get('content-type') || '';
        setPptxPdfAvailable(res.ok && ct.includes('pdf'));
      })
      .catch(() => setPptxPdfAvailable(false));
  }, [basePath]);

  const versionTag = docMeta.updatedAt ? `?v=${encodeURIComponent(docMeta.updatedAt)}` : '';
  const activeYear = selectedWorkYear || docMeta.docsYear || docMeta.year || 2026;

  const documents = useMemo(() => [
    {
      id: 'a6-dijital',
      title: `${activeYear} İPC Cep El Kitabı (A6 Dijital)`,
      subtitle: 'Telefon, tablet ve sahada hızlı kullanım için dijital sürüm',
      badge: 'A6 Dijital PDF',
      badgeColor: '#0284c7',
      badgeBg: '#e0f2fe',
      icon: BookOpen,
      previewUrl: `${basePath}/2027_IPC_Cep_El_Kitabi_A6_Dijital.pdf${versionTag}`,
      downloadUrl: `${basePath}/2027_IPC_Cep_El_Kitabi_A6_Dijital.pdf${versionTag}`,
      downloadName: `${activeYear}_IPC_Cep_El_Kitabi_A6_Dijital.pdf`,
      sizeText: '4.2 MB',
    },
    {
      id: 'a5-baski',
      title: `${activeYear} İPC Cep El Kitabı (A5 Baskı)`,
      subtitle: 'Yazıcı ve matbaa baskısı için A5 sürüm',
      badge: 'A5 Baskı PDF',
      badgeColor: '#059669',
      badgeBg: '#d1fae5',
      icon: Printer,
      previewUrl: `${basePath}/2027_IPC_Cep_El_Kitabi_A5_Baski.pdf${versionTag}`,
      downloadUrl: `${basePath}/2027_IPC_Cep_El_Kitabi_A5_Baski.pdf${versionTag}`,
      downloadName: `${activeYear}_IPC_Cep_El_Kitabi_A5_Baski.pdf`,
      sizeText: '3.5 MB',
    },
    {
      id: 'pptx-sunum',
      title: `Sinop ${activeYear} İPC El Kitabı (Görsel Sunum)`,
      subtitle: 'Eğitim ve toplantılar için görsel sunum',
      badge: 'PowerPoint (.pptx)',
      badgeColor: '#c2410c',
      badgeBg: '#ffedd5',
      icon: Presentation,
      previewUrl: `${basePath}/Sinop_2027_IPC_El_Kitabi_Sunum.pdf${versionTag}`,
      downloadUrl: `${basePath}/Sinop_2027_IPC_El_Kitabi_Sunum.pptx${versionTag}`,
      downloadName: `Sinop_${activeYear}_IPC_El_Kitabi_Gorsel_Sunum.pptx`,
      sizeText: '6.3 MB',
      isPresentation: true,
    },
  ], [activeYear, basePath, versionTag]);

  const selectedDoc = documents.find((d) => d.id === selectedId) || documents[0];
  const canPreviewSelected = !selectedDoc.isPresentation || pptxPdfAvailable;

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '20px', maxWidth: '1440px', margin: '0 auto' }}>
      {/* Üst Başlık */}
      <div style={{ background: 'white', borderRadius: '16px', padding: '20px 24px', border: '1px solid #e2e8f0', boxShadow: '0 2px 6px rgba(0,0,0,0.04)', display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '12px' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
          <div style={{ width: '42px', height: '42px', borderRadius: '12px', background: '#eff6ff', color: '#2563eb', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
            <BookOpen size={22} />
          </div>
          <div>
            <h2 style={{ margin: 0, fontSize: '20px', color: '#0f172a' }}>{activeYear} İPC El Kitapçıkları ve Görsel Sunum</h2>
            <p style={{ margin: '2px 0 0', fontSize: '13px', color: '#64748b' }}>
              Saha denetimleri, baskı ve eğitimler için güncel {activeYear} yılı İdari Para Cezaları kitapçıkları ve PowerPoint sunumu.
            </p>
          </div>
        </div>
      </div>

      {/* 3 Doküman Kartı */}
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(300px, 1fr))', gap: '16px' }}>
        {documents.map((doc) => {
          const IconComp = doc.icon;
          const isSelected = selectedDoc.id === doc.id;
          return (
            <div
              key={doc.id}
              onClick={() => setSelectedId(doc.id)}
              style={{
                background: 'white',
                borderRadius: '14px',
                padding: '20px',
                border: isSelected ? '2px solid #2563eb' : '1px solid #e2e8f0',
                boxShadow: isSelected ? '0 8px 20px rgba(37, 99, 235, 0.12)' : '0 2px 6px rgba(0,0,0,0.04)',
                cursor: 'pointer',
                transition: 'all 0.2s',
                display: 'flex',
                flexDirection: 'column',
                justifyContent: 'space-between',
                gap: '14px',
              }}
            >
              <div>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '12px' }}>
                  <div style={{ width: '38px', height: '38px', borderRadius: '10px', background: doc.badgeBg, color: doc.badgeColor, display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
                    <IconComp size={20} />
                  </div>
                  <span style={{ fontSize: '11px', fontWeight: '700', padding: '4px 10px', borderRadius: '20px', background: doc.badgeBg, color: doc.badgeColor }}>
                    {doc.badge} • {doc.sizeText}
                  </span>
                </div>
                <h3 style={{ margin: '0 0 6px', fontSize: '15px', color: '#0f172a' }}>{doc.title}</h3>
                <p style={{ margin: 0, fontSize: '12.5px', color: '#64748b', lineHeight: '1.5' }}>{doc.subtitle}</p>
              </div>

              <div style={{ display: 'flex', gap: '8px', flexWrap: 'wrap' }} onClick={(e) => e.stopPropagation()}>
                {(!doc.isPresentation || pptxPdfAvailable) && (
                  <button
                    onClick={() => setSelectedId(doc.id)}
                    style={{
                      flex: 1, display: 'inline-flex', alignItems: 'center', justifyContent: 'center', gap: '6px',
                      padding: '8px 12px', borderRadius: '8px', border: 'none',
                      background: isSelected ? '#2563eb' : '#eff6ff',
                      color: isSelected ? 'white' : '#1d4ed8',
                      fontWeight: '600', fontSize: '12.5px', cursor: 'pointer'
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
                    background: doc.isPresentation ? '#ea580c' : '#f8fafc',
                    border: doc.isPresentation ? 'none' : '1px solid #cbd5e1',
                    color: doc.isPresentation ? 'white' : '#334155',
                    fontWeight: '600', fontSize: '12.5px', textDecoration: 'none'
                  }}
                >
                  <Download size={14} /> {doc.isPresentation ? 'PowerPoint İndir' : 'İndir'}
                </a>
              </div>
            </div>
          );
        })}
      </div>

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
            style={{ width: '100%', height: 'calc(100vh - 340px)', minHeight: '620px', border: 'none', background: '#525659' }}
          />
        ) : (
          <div style={{ padding: '60px 24px', textAlign: 'center', color: '#475569' }}>
            <Presentation size={48} color="#ea580c" style={{ marginBottom: '12px' }} />
            <h3 style={{ margin: '0 0 8px', color: '#0f172a' }}>{selectedDoc.title}</h3>
            <p style={{ margin: '0 0 20px', fontSize: '14px', color: '#64748b' }}>
              PowerPoint sunum dosyasını bilgisayarınıza indirip doğrudan açabilirsiniz.
            </p>
            <a
              href={selectedDoc.downloadUrl}
              download={selectedDoc.downloadName}
              style={{
                display: 'inline-flex', alignItems: 'center', gap: '8px',
                padding: '12px 24px', borderRadius: '10px', background: '#ea580c',
                color: 'white', fontWeight: '700', fontSize: '14px', textDecoration: 'none'
              }}
            >
              <Download size={18} /> Sunumu İndir (.pptx)
            </a>
          </div>
        )}
      </div>
    </div>
  );
};

export default IpcKitapcikSunum;
