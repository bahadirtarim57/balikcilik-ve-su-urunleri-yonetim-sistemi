import React, { useState, useEffect, useMemo, useRef } from 'react';
import { useNavigate } from 'react-router-dom';
import {
  FileText, Upload, Send, ExternalLink, CheckCircle2, AlertTriangle,
  BookOpen, Trash2, Copy, Scale, RefreshCw, ChevronRight, FileUp
} from 'lucide-react';
import { toast } from 'react-hot-toast';
import {
  MEVZUAT_CONFIG,
  getMevzuatArticles,
  getMevzuatMeta,
  saveMevzuatArticles,
  parseMevzuatText,
  extractTextFromPdf,
} from '../utils/mevzuatManager';

const MevzuatYukle = ({ category = 'kanun', selectedWorkYear }) => {
  const navigate = useNavigate();
  const fileInputRef = useRef(null);

  const [tebligSubTab, setTebligSubTab] = useState('teblig_ticari');
  const activeKey = category === 'teblig' ? tebligSubTab : category;
  const config = MEVZUAT_CONFIG[activeKey] || MEVZUAT_CONFIG.kanun;

  const [rawText, setRawText] = useState('');
  const [sourceLabel, setSourceLabel] = useState('Kopyala-Yapıştır');
  const [isReadingPdf, setIsReadingPdf] = useState(false);
  const [isSaving, setIsSaving] = useState(false);
  const [previewSelectedIdx, setPreviewSelectedIdx] = useState(0);
  const [savedArticles, setSavedArticles] = useState(() => getMevzuatArticles(activeKey, selectedWorkYear));
  const [meta, setMeta] = useState(() => getMevzuatMeta(selectedWorkYear, activeKey));

  useEffect(() => {
    setRawText('');
    setSourceLabel('Kopyala-Yapıştır');
    setPreviewSelectedIdx(0);
    setSavedArticles(getMevzuatArticles(activeKey, selectedWorkYear));
    setMeta(getMevzuatMeta(selectedWorkYear, activeKey));
  }, [activeKey, selectedWorkYear]);

  useEffect(() => {
    const refresh = () => {
      setSavedArticles(getMevzuatArticles(activeKey, selectedWorkYear));
      setMeta(getMevzuatMeta(selectedWorkYear, activeKey));
    };
    window.addEventListener('mevzuatUpdated', refresh);
    window.addEventListener('settingsSynced', refresh);
    return () => {
      window.removeEventListener('mevzuatUpdated', refresh);
      window.removeEventListener('settingsSynced', refresh);
    };
  }, [activeKey, selectedWorkYear]);

  const parsedArticles = useMemo(() => parseMevzuatText(rawText), [rawText]);

  const handlePdfSelect = async (e) => {
    const file = e.target.files?.[0];
    if (!file) return;
    if (!file.name.toLowerCase().endsWith('.pdf')) {
      toast.error('Lütfen PDF uzantılı bir dosya seçin.');
      e.target.value = '';
      return;
    }

    setIsReadingPdf(true);
    const loadingToast = toast.loading(`PDF okunuyor: ${file.name}`);
    try {
      const extracted = await extractTextFromPdf(file);
      if (!extracted || extracted.trim().length < 20) {
        toast.error('PDF içinden metin okunamadı. Taranmış resim PDF olabilir; metni kopyalayıp yapıştırabilirsiniz.', { id: loadingToast });
      } else {
        setRawText(extracted);
        setSourceLabel(`PDF: ${file.name}`);
        setPreviewSelectedIdx(0);
        const count = parseMevzuatText(extracted).length;
        toast.success(`PDF okundu! ${count} madde algılandı.`, { id: loadingToast });
      }
    } catch (err) {
      console.error('PDF okuma hatası:', err);
      toast.error('PDF okunurken hata oluştu: ' + err.message, { id: loadingToast });
    } finally {
      setIsReadingPdf(false);
      e.target.value = '';
    }
  };

  const handleLoadExistingToEditor = () => {
    if (!savedArticles || savedArticles.length === 0) {
      toast.error('Kayıtlı mevcut madde bulunamadı.');
      return;
    }
    const combined = savedArticles.map((a) => a.icerik).join('\n\n');
    setRawText(combined);
    setSourceLabel('Mevcut Metin Düzenleme');
    setPreviewSelectedIdx(0);
    toast.success(`Mevcut ${savedArticles.length} madde kutuya yüklendi.`);
  };

  const handleSaveAndSend = async () => {
    if (parsedArticles.length === 0) {
      toast.error('Kaydedilecek madde algılanamadı! Lütfen metnin "Madde 1 -" veya "MADDE 1-" şeklinde başladığından emin olun.');
      return;
    }

    const confirmed = window.confirm(
      `${selectedWorkYear ? selectedWorkYear + ' yılı ' : ''}"${config.shortLabel}" için ${parsedArticles.length} madde algılandı.\n\nBu maddeler kaydedilip Mevzuat Rehberi'ne gönderilsin mi?`
    );
    if (!confirmed) return;

    setIsSaving(true);
    try {
      await saveMevzuatArticles(activeKey, parsedArticles, sourceLabel, selectedWorkYear);
      setSavedArticles(parsedArticles);
      setMeta(getMevzuatMeta(selectedWorkYear, activeKey));
      toast.success(`${selectedWorkYear ? selectedWorkYear + ' yılı için ' : ''}${parsedArticles.length} madde kaydedildi ve Mevzuat Rehberi'ne gönderildi!`);
    } catch (err) {
      console.error(err);
      toast.error('Kaydetme sırasında hata oluştu: ' + err.message);
    } finally {
      setIsSaving(false);
    }
  };

  const displayList = rawText.trim() ? parsedArticles : savedArticles;
  const activePreviewArticle = displayList[previewSelectedIdx] || displayList[0] || null;

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '20px', maxWidth: '1400px', margin: '0 auto' }}>
      {/* Üst Başlık Kartı */}
      <div style={{ background: 'white', borderRadius: '16px', padding: '20px 24px', border: '1px solid #e2e8f0', boxShadow: '0 2px 6px rgba(0,0,0,0.04)', display: 'flex', flexWrap: 'wrap', justifyContent: 'space-between', alignItems: 'center', gap: '16px' }}>
        <div>
          <div style={{ display: 'flex', alignItems: 'center', gap: '10px', marginBottom: '6px' }}>
            <div style={{ width: '38px', height: '38px', borderRadius: '10px', background: '#eff6ff', color: '#2563eb', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
              <Scale size={20} />
            </div>
            <div>
              <h2 style={{ margin: 0, fontSize: '20px', color: '#0f172a' }}>{config.label}</h2>
              <div style={{ fontSize: '13px', color: '#64748b', marginTop: '2px' }}>
                Şu an Mevzuat Rehberi&apos;nde <strong>{savedArticles.length} madde</strong> kayıtlı
                {meta?.updatedAt && (
                  <span> • Son güncelleme: <strong>{new Date(meta.updatedAt).toLocaleString('tr-TR')}</strong> ({meta.source})</span>
                )}
              </div>
            </div>
          </div>
        </div>

        <div style={{ display: 'flex', flexWrap: 'wrap', gap: '10px', alignItems: 'center' }}>
          <a
            href={config.mevzuatPageUrl}
            target="_blank"
            rel="noopener noreferrer"
            style={{
              display: 'inline-flex', alignItems: 'center', gap: '6px',
              padding: '9px 14px', borderRadius: '8px', background: '#f8fafc',
              border: '1px solid #cbd5e1', color: '#334155', fontSize: '13px',
              fontWeight: '600', textDecoration: 'none'
            }}
          >
            <ExternalLink size={15} /> mevzuat.gov.tr&apos;de Aç
          </a>
          <button
            onClick={() => navigate('/kanun-maddeleri', { state: { activeTab: activeKey } })}
            style={{
              display: 'inline-flex', alignItems: 'center', gap: '6px',
              padding: '9px 14px', borderRadius: '8px', background: '#eff6ff',
              border: '1px solid #bfdbfe', color: '#1d4ed8', fontSize: '13px',
              fontWeight: '600', cursor: 'pointer'
            }}
          >
            <BookOpen size={15} /> Mevzuat Rehberinde Gör
          </button>
        </div>
      </div>

      {/* Tebliğ Alt Sekmeleri */}
      {category === 'teblig' && (
        <div style={{ display: 'flex', gap: '12px' }}>
          <button
            onClick={() => setTebligSubTab('teblig_ticari')}
            style={{
              flex: 1, padding: '14px 20px', borderRadius: '12px', cursor: 'pointer',
              border: tebligSubTab === 'teblig_ticari' ? '2px solid #2563eb' : '1px solid #e2e8f0',
              background: tebligSubTab === 'teblig_ticari' ? '#eff6ff' : 'white',
              color: tebligSubTab === 'teblig_ticari' ? '#1d4ed8' : '#475569',
              fontWeight: '700', fontSize: '14px', textAlign: 'left',
              display: 'flex', justifyContent: 'space-between', alignItems: 'center'
            }}
          >
            <span>Tebliğ 6/1 — Ticari Amaçlı Su Ürünleri Avcılığı</span>
            <span style={{ fontSize: '12px', padding: '3px 10px', borderRadius: '20px', background: tebligSubTab === 'teblig_ticari' ? '#2563eb' : '#e2e8f0', color: tebligSubTab === 'teblig_ticari' ? 'white' : '#475569' }}>
              {getMevzuatArticles('teblig_ticari', selectedWorkYear).length} Madde
            </span>
          </button>

          <button
            onClick={() => setTebligSubTab('teblig_amator')}
            style={{
              flex: 1, padding: '14px 20px', borderRadius: '12px', cursor: 'pointer',
              border: tebligSubTab === 'teblig_amator' ? '2px solid #2563eb' : '1px solid #e2e8f0',
              background: tebligSubTab === 'teblig_amator' ? '#eff6ff' : 'white',
              color: tebligSubTab === 'teblig_amator' ? '#1d4ed8' : '#475569',
              fontWeight: '700', fontSize: '14px', textAlign: 'left',
              display: 'flex', justifyContent: 'space-between', alignItems: 'center'
            }}
          >
            <span>Tebliğ 6/2 — Amatör Amaçlı Su Ürünleri Avcılığı</span>
            <span style={{ fontSize: '12px', padding: '3px 10px', borderRadius: '20px', background: tebligSubTab === 'teblig_amator' ? '#2563eb' : '#e2e8f0', color: tebligSubTab === 'teblig_amator' ? 'white' : '#475569' }}>
              {getMevzuatArticles('teblig_amator', selectedWorkYear).length} Madde
            </span>
          </button>
        </div>
      )}

      {/* Ana İki Sütunlu Alan */}
      <div style={{ display: 'grid', gridTemplateColumns: 'minmax(0, 1.15fr) minmax(0, 1fr)', gap: '20px', alignItems: 'start' }}>
        {/* Sol Sütun: PDF Seç + Kopyala Yapıştır */}
        <div style={{ background: 'white', borderRadius: '16px', padding: '24px', border: '1px solid #e2e8f0', boxShadow: '0 2px 6px rgba(0,0,0,0.04)', display: 'flex', flexDirection: 'column', gap: '18px' }}>
          {/* 1. Yol: PDF Seç */}
          <div style={{ background: '#f8fafc', border: '2px dashed #cbd5e1', borderRadius: '12px', padding: '18px', display: 'flex', alignItems: 'center', justifyContent: 'space-between', gap: '16px', flexWrap: 'wrap' }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
              <div style={{ width: '42px', height: '42px', borderRadius: '10px', background: '#dbeafe', color: '#2563eb', display: 'flex', alignItems: 'center', justifyContent: 'center', flexShrink: 0 }}>
                <FileUp size={22} />
              </div>
              <div>
                <div style={{ fontWeight: '700', fontSize: '14px', color: '#1e293b' }}>1. Yol: PDF Dosyası Seç</div>
                <div style={{ fontSize: '12px', color: '#64748b' }}>İndirdiğiniz güncel PDF dosyasını seçin, maddeler otomatik okunsun.</div>
              </div>
            </div>
            <input
              ref={fileInputRef}
              type="file"
              accept=".pdf,application/pdf"
              onChange={handlePdfSelect}
              style={{ display: 'none' }}
            />
            <button
              onClick={() => fileInputRef.current?.click()}
              disabled={isReadingPdf}
              style={{
                display: 'inline-flex', alignItems: 'center', gap: '8px',
                padding: '10px 18px', borderRadius: '8px', border: 'none',
                background: '#2563eb', color: 'white', fontWeight: '600',
                fontSize: '13px', cursor: isReadingPdf ? 'wait' : 'pointer'
              }}
            >
              <Upload size={15} /> {isReadingPdf ? 'PDF Okunuyor...' : 'PDF Dosyası Seç'}
            </button>
          </div>

          {/* 2. Yol: Kopyala-Yapıştır */}
          <div>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '8px', flexWrap: 'wrap', gap: '8px' }}>
              <label style={{ fontWeight: '700', fontSize: '14px', color: '#1e293b', display: 'flex', alignItems: 'center', gap: '6px' }}>
                <Copy size={15} color="#3b82f6" /> 2. Yol: Metni Buraya Yapıştır (Ctrl + V)
              </label>
              <div style={{ display: 'flex', gap: '8px' }}>
                <button
                  onClick={handleLoadExistingToEditor}
                  style={{
                    padding: '5px 10px', borderRadius: '6px', border: '1px solid #cbd5e1',
                    background: '#f8fafc', color: '#475569', fontSize: '12px',
                    fontWeight: '600', cursor: 'pointer', display: 'inline-flex', alignItems: 'center', gap: '5px'
                  }}
                >
                  <RefreshCw size={12} /> Mevcut Metni Getir
                </button>
                {rawText && (
                  <button
                    onClick={() => { setRawText(''); setSourceLabel('Kopyala-Yapıştır'); setPreviewSelectedIdx(0); }}
                    style={{
                      padding: '5px 10px', borderRadius: '6px', border: '1px solid #fecaca',
                      background: '#fef2f2', color: '#dc2626', fontSize: '12px',
                      fontWeight: '600', cursor: 'pointer', display: 'inline-flex', alignItems: 'center', gap: '5px'
                    }}
                  >
                    <Trash2 size={12} /> Temizle
                  </button>
                )}
              </div>
            </div>

            <textarea
              value={rawText}
              onChange={(e) => {
                setRawText(e.target.value);
                setSourceLabel('Kopyala-Yapıştır');
                setPreviewSelectedIdx(0);
              }}
              placeholder={`mevzuat.gov.tr veya Resmi Gazete'den kopyaladığınız "${config.shortLabel}" metnini buraya yapıştırın (Ctrl + V)...\n\nÖrnek:\nMADDE 1- (1) Bu Kanunun amacı...\nMADDE 2- (1) Tanımlar...`}
              style={{
                width: '100%', minHeight: '340px', padding: '14px', borderRadius: '10px',
                border: '1px solid #cbd5e1', fontSize: '13px', lineHeight: '1.6',
                fontFamily: 'inherit', resize: 'vertical', boxSizing: 'border-box',
                background: '#ffffff', color: '#1e293b'
              }}
            />
          </div>

          {/* Algılama Durumu + Gönder Butonu */}
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: '12px', flexWrap: 'wrap', paddingTop: '6px', borderTop: '1px solid #f1f5f9' }}>
            <div>
              {rawText.trim() ? (
                parsedArticles.length > 0 ? (
                  <span style={{ display: 'inline-flex', alignItems: 'center', gap: '6px', color: '#059669', fontWeight: '700', fontSize: '14px' }}>
                    <CheckCircle2 size={18} /> {parsedArticles.length} madde algılandı ve gönderilmeye hazır
                  </span>
                ) : (
                  <span style={{ display: 'inline-flex', alignItems: 'center', gap: '6px', color: '#d97706', fontWeight: '600', fontSize: '13px' }}>
                    <AlertTriangle size={16} /> Henüz &quot;Madde 1 -&quot; / &quot;MADDE 1-&quot; formatında başlık algılanmadı
                  </span>
                )
              ) : (
                <span style={{ fontSize: '13px', color: '#64748b' }}>
                  PDF seçin veya metin yapıştırın.
                </span>
              )}
            </div>

            <button
              onClick={handleSaveAndSend}
              disabled={isSaving || parsedArticles.length === 0}
              style={{
                display: 'inline-flex', alignItems: 'center', gap: '8px',
                padding: '12px 22px', borderRadius: '10px', border: 'none',
                background: parsedArticles.length > 0 ? '#059669' : '#cbd5e1',
                color: 'white', fontWeight: '700', fontSize: '14px',
                cursor: parsedArticles.length > 0 && !isSaving ? 'pointer' : 'not-allowed',
                boxShadow: parsedArticles.length > 0 ? '0 4px 10px rgba(5, 150, 105, 0.25)' : 'none'
              }}
            >
              <Send size={16} />
              {isSaving ? 'Gönderiliyor...' : 'Kaydet ve Mevzuat Rehberine Gönder'}
            </button>
          </div>
        </div>

        {/* Sağ Sütun: Önizleme */}
        <div style={{ background: 'white', borderRadius: '16px', border: '1px solid #e2e8f0', boxShadow: '0 2px 6px rgba(0,0,0,0.04)', overflow: 'hidden', display: 'flex', flexDirection: 'column', height: '580px' }}>
          <div style={{ padding: '16px 20px', background: '#f8fafc', borderBottom: '1px solid #e2e8f0', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
            <div style={{ fontWeight: '700', fontSize: '14px', color: '#1e293b', display: 'flex', alignItems: 'center', gap: '8px' }}>
              <FileText size={16} color="#3b82f6" />
              {rawText.trim() ? 'Gönderilecek Maddeler Önizlemesi' : 'Mevzuat Rehberindeki Mevcut Maddeler'}
            </div>
            <span style={{ fontSize: '12px', fontWeight: '700', padding: '3px 10px', borderRadius: '20px', background: rawText.trim() ? '#dcfce7' : '#e2e8f0', color: rawText.trim() ? '#166534' : '#475569' }}>
              {displayList.length} Madde
            </span>
          </div>

          {displayList.length === 0 ? (
            <div style={{ flex: 1, display: 'flex', alignItems: 'center', justifyContent: 'center', color: '#94a3b8', padding: '24px', textAlign: 'center', fontSize: '14px' }}>
              Önizlenecek madde yok. Sol taraftan PDF seçin veya metin yapıştırın.
            </div>
          ) : (
            <div style={{ flex: 1, display: 'grid', gridTemplateColumns: '150px 1fr', overflow: 'hidden' }}>
              {/* Madde Listesi */}
              <div style={{ borderRight: '1px solid #e2e8f0', overflowY: 'auto', padding: '8px', background: '#fcfcfd' }}>
                {displayList.map((item, idx) => (
                  <div
                    key={`${item.madde}-${idx}`}
                    onClick={() => setPreviewSelectedIdx(idx)}
                    style={{
                      padding: '8px 10px', borderRadius: '6px', cursor: 'pointer', marginBottom: '4px',
                      fontSize: '13px', fontWeight: idx === previewSelectedIdx ? '700' : '500',
                      background: idx === previewSelectedIdx ? '#eff6ff' : 'transparent',
                      color: idx === previewSelectedIdx ? '#1d4ed8' : '#334155',
                      display: 'flex', alignItems: 'center', justifyContent: 'space-between'
                    }}
                  >
                    <span style={{ whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis' }}>
                      Madde {item.madde}
                    </span>
                    <ChevronRight size={13} color={idx === previewSelectedIdx ? '#3b82f6' : '#cbd5e1'} />
                  </div>
                ))}
              </div>

              {/* Seçili Madde Metni */}
              <div style={{ overflowY: 'auto', padding: '16px 20px' }}>
                {activePreviewArticle && (
                  <>
                    <div style={{ display: 'inline-block', padding: '4px 10px', background: '#dbeafe', color: '#1e40af', borderRadius: '16px', fontSize: '12px', fontWeight: '700', marginBottom: '10px' }}>
                      {activePreviewArticle.baslik}
                    </div>
                    <div style={{ fontSize: '13px', color: '#334155', lineHeight: '1.7', whiteSpace: 'pre-wrap' }}>
                      {activePreviewArticle.icerik}
                    </div>
                  </>
                )}
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export default MevzuatYukle;
