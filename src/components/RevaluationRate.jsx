import React, { useState, useEffect } from 'react';
import { TrendingUp, AlertCircle, CheckCircle, RotateCcw, BookOpen, Presentation, Database } from 'lucide-react';
import { setItem } from '../lib/storage';

export default function RevaluationRate({ selectedWorkYear }) {
  const [inflationRate, setInflationRate] = useState('');
  const [targetYear, setTargetYear] = useState(selectedWorkYear ? String(selectedWorkYear) : '');
  const [meta, setMeta] = useState({ activeYear: 2026, year: 2026, docsYear: 2027, availableYears: [2026], lastRate: null, updatedAt: null, hasBackup: false });
  const [isProcessing, setIsProcessing] = useState(false);
  const [status, setStatus] = useState('');
  const [lastStats, setLastStats] = useState(null);

  const fetchMeta = async () => {
    try {
      const res = await fetch(`/dokumanlar/meta.json?t=${Date.now()}`);
      if (res.ok) {
        const data = await res.json();
        setMeta(data);
        if (!selectedWorkYear) {
          setTargetYear(String((data.activeYear || data.year || 2026) + 1));
        }
      }
    } catch (e) {}
  };

  useEffect(() => {
    fetchMeta();
  }, []);

  useEffect(() => {
    if (selectedWorkYear) {
      setTargetYear(String(selectedWorkYear));
    }
  }, [selectedWorkYear]);

  const handleApplyIncrease = async () => {
    if (!inflationRate) return;
    const percentage = parseFloat(inflationRate.replace(',', '.'));
    const yearNum = parseInt(targetYear, 10);

    if (isNaN(percentage)) {
      setStatus('error: Lütfen geçerli bir zam oranı girin.');
      return;
    }
    if (isNaN(yearNum) || yearNum < 2020 || yearNum > 2100) {
      setStatus('error: Lütfen geçerli bir yıl girin (Örn: 2028).');
      return;
    }

    const confirmMsg =
      `%${percentage} Yeniden Değerlendirme Oranı uygulanacak ve ${yearNum} yılı güncellenecektir:\n\n` +
      `• Tüm sistem ceza oranları\n` +
      `• İPC El Kitabı ve Kitapçığı\n` +
      `• İPC El Kitabı Sunumu\n\n` +
      `(İşlem öncesi otomatik yedek alınacaktır. İstediğiniz zaman geri alabilirsiniz.)\n\nOnaylıyor musunuz?`;

    if (!window.confirm(confirmMsg)) return;

    setIsProcessing(true);
    setStatus('');
    setLastStats(null);

    try {
      const response = await fetch('/api/apply-increase', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ percentage, year: yearNum })
      });
      const data = await response.json();
      if (data.success) {
        if (Array.isArray(data.cezalar)) {
          localStorage.setItem('cezalarData_active_v4', JSON.stringify(data.cezalar));
          setItem('cezalar', JSON.stringify(data.cezalar));
        }
        if (data.meta) {
          setMeta(data.meta);
          const newAct = data.meta.activeYear || data.meta.year || yearNum;
          setTargetYear(String(newAct + 1));
          localStorage.setItem('app-selectedWorkYear', String(newAct));
          window.dispatchEvent(new Event('workYearUpdated'));
        }
        setLastStats(data.stats || null);
        setStatus(
          `success: %${percentage} oranı başarıyla uygulandı (${yearNum} yılı). Tüm cezalar, A6/A5 kitapçıklar ve PowerPoint sunumu güncellendi. Yeni tutarların tüm ekranlara yansıması için sayfayı yenileyin (F5).`
        );
        setInflationRate('');
      } else {
        setStatus('error: Hata: ' + (data.error || 'İşlem başarısız oldu.'));
      }
    } catch (e) {
      setStatus('error: Sunucu bağlantısı kurulamadı. Bu işlem yerel sunucu (localhost:5174) üzerinden çalışır. Hata: ' + e.message);
    } finally {
      setIsProcessing(false);
    }
  };

  const handleRollback = async () => {
    if (!window.confirm('Son Yeniden Değerlendirme işlemi geri alınacak; önceki ceza oranları, kitapçıklar ve PowerPoint sunumu birebir geri yüklenecek. Emin misiniz?')) {
      return;
    }

    setIsProcessing(true);
    setStatus('');
    setLastStats(null);

    try {
      const response = await fetch('/api/rollback-increase', { method: 'POST' });
      const data = await response.json();
      if (data.success) {
        if (Array.isArray(data.cezalar)) {
          localStorage.setItem('cezalarData_active_v4', JSON.stringify(data.cezalar));
          setItem('cezalar', JSON.stringify(data.cezalar));
        }
        if (data.meta) {
          setMeta(data.meta);
          const actY = data.meta.activeYear || data.meta.year || 2026;
          setTargetYear(String(actY + 1));
          localStorage.setItem('app-selectedWorkYear', String(actY));
          window.dispatchEvent(new Event('workYearUpdated'));
        }
        setStatus('success: Önceki yedek başarıyla geri yüklendi! Tüm cezalar, kitapçıklar ve sunum eski haline döndü. Sayfayı yenileyin (F5).');
      } else {
        setStatus('error: Geri alma hatası: ' + (data.error || 'Bilinmeyen hata'));
      }
    } catch (e) {
      setStatus('error: Geri alma hatası: ' + e.message);
    } finally {
      setIsProcessing(false);
    }
  };

  return (
    <div className="module-container">
      <div className="module-header glass-panel" style={{ marginBottom: '20px' }}>
        <div className="header-left">
          <h2><TrendingUp size={24} style={{ marginRight: '8px', verticalAlign: 'middle' }} />Yeniden Değerlendirme Oranı</h2>
          <p>Tek tıkla tüm idari para cezalarını, kitapçıkları ve sunumu seçili yıla güncelleyin.</p>
        </div>
      </div>

      <div className="module-content glass-panel" style={{ border: '2px solid #f59e0b', maxWidth: '680px', margin: '0 auto' }}>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '15px', borderBottom: '2px solid #fde68a', paddingBottom: '10px', flexWrap: 'wrap', gap: '8px' }}>
          <h3 style={{ fontSize: '1.2rem', margin: 0, color: '#b45309', display: 'flex', alignItems: 'center', gap: '8px' }}>
            <TrendingUp size={20} /> Yeniden Değerlendirme (Toplu Güncelleme)
          </h3>
          <span style={{ fontSize: '12px', fontWeight: '700', padding: '4px 12px', borderRadius: '20px', background: '#fef3c7', color: '#92400e' }}>
            Seçili Yıl: {selectedWorkYear || targetYear || meta.activeYear || meta.year}
          </span>
        </div>

        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(180px, 1fr))', gap: '10px', marginBottom: '20px' }}>
          <div style={{ padding: '10px 12px', background: '#f8fafc', borderRadius: '8px', border: '1px solid #e2e8f0', fontSize: '12.5px', color: '#334155', display: 'flex', alignItems: 'center', gap: '8px' }}>
            <Database size={16} color="#2563eb" /> Tüm Sistem Cezaları
          </div>
          <div style={{ padding: '10px 12px', background: '#f8fafc', borderRadius: '8px', border: '1px solid #e2e8f0', fontSize: '12.5px', color: '#334155', display: 'flex', alignItems: 'center', gap: '8px' }}>
            <BookOpen size={16} color="#059669" /> İPC El Kitabı ve Kitapçığı
          </div>
          <div style={{ padding: '10px 12px', background: '#f8fafc', borderRadius: '8px', border: '1px solid #e2e8f0', fontSize: '12.5px', color: '#334155', display: 'flex', alignItems: 'center', gap: '8px' }}>
            <Presentation size={16} color="#ea580c" /> İPC El Kitabı Sunumu
          </div>
        </div>

        {status && (
          <div style={{ marginBottom: '20px', padding: '12px 14px', background: status.startsWith('error') ? '#fee2e2' : '#dcfce7', color: status.startsWith('error') ? '#b91c1c' : '#15803d', borderRadius: '8px', fontSize: '13.5px', display: 'flex', alignItems: 'flex-start', gap: '8px', lineHeight: '1.5' }}>
            {status.startsWith('error') ? <AlertCircle size={20} style={{ flexShrink: 0, marginTop: '2px' }} /> : <CheckCircle size={20} style={{ flexShrink: 0, marginTop: '2px' }} />}
            <div>{status.split(': ').slice(1).join(': ')}</div>
          </div>
        )}

        {lastStats && (
          <div style={{ marginBottom: '20px', padding: '12px 14px', background: '#f0f9ff', border: '1px solid #bae6fd', borderRadius: '8px', fontSize: '13px', color: '#0369a1' }}>
            <strong>Güncelleme Özeti:</strong> {lastStats.jsonUpdated} sistem cezası güncellendi (önceki yıl arşive kaydedildi)
            {lastStats.docsUpdated
              ? ` • ${lastStats.pptxChanges} PowerPoint tutarı • ${lastStats.pdfA6Changes} A6 PDF tutarı • ${lastStats.pdfA5Changes} A5 PDF tutarı güncellendi.`
              : ` • Kitapçıklar ve PowerPoint zaten ${meta.docsYear || 2027} yılına güncel olduğu için korundu.`}
          </div>
        )}

        <div style={{ display: 'grid', gridTemplateColumns: '140px 1fr auto', gap: '12px', alignItems: 'end' }}>
          <div>
            <label style={{ display: 'block', fontSize: '13px', fontWeight: 'bold', color: '#475569', marginBottom: '6px' }}>Yeni Yıl</label>
            <input
              type="number"
              value={targetYear}
              onChange={(e) => setTargetYear(e.target.value)}
              disabled={isProcessing}
              style={{ width: '100%', padding: '12px 14px', borderRadius: '8px', border: '1px solid #cbd5e1', outline: 'none', fontWeight: 'bold', fontSize: '16px', boxSizing: 'border-box' }}
            />
          </div>

          <div>
            <label style={{ display: 'block', fontSize: '13px', fontWeight: 'bold', color: '#475569', marginBottom: '6px' }}>Zam Oranı (%)</label>
            <div style={{ position: 'relative' }}>
              <span style={{ position: 'absolute', left: '12px', top: '50%', transform: 'translateY(-50%)', color: '#64748b', fontWeight: 'bold', fontSize: '16px' }}>%</span>
              <input
                type="text"
                value={inflationRate}
                onChange={(e) => setInflationRate(e.target.value)}
                disabled={isProcessing}
                placeholder="Örn: 43.93"
                style={{ width: '100%', padding: '12px 16px 12px 34px', borderRadius: '8px', border: '1px solid #cbd5e1', outline: 'none', fontWeight: 'bold', fontSize: '16px', boxSizing: 'border-box' }}
              />
            </div>
          </div>

          <button
            onClick={handleApplyIncrease}
            disabled={isProcessing}
            style={{
              background: isProcessing ? '#94a3b8' : '#f59e0b',
              color: 'white', border: 'none', padding: '12px 24px', borderRadius: '8px',
              cursor: isProcessing ? 'wait' : 'pointer', fontWeight: 'bold', fontSize: '15px',
              display: 'flex', alignItems: 'center', gap: '8px', height: '46px'
            }}
          >
            <TrendingUp size={18} /> {isProcessing ? 'Güncelleniyor...' : 'Uygula'}
          </button>
        </div>

        {(() => {
          const curY = Number(selectedWorkYear || targetYear || meta.activeYear || meta.year || 2026);
          const appliedRate = meta.yearRates?.[String(curY)];
          const canRollback = Boolean(meta.hasBackup && curY === (meta.activeYear || meta.year));
          if (appliedRate === undefined && !canRollback) return null;
          return (
            <div style={{ marginTop: '20px', paddingTop: '16px', borderTop: '1px dashed #cbd5e1', display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '10px' }}>
              <span style={{ fontSize: '12.5px', color: '#64748b' }}>
                {appliedRate !== undefined && `${curY} yılı uygulanan oran: %${appliedRate}`}
              </span>
              {canRollback && (
                <button
                  onClick={handleRollback}
                  disabled={isProcessing}
                  style={{
                    display: 'inline-flex', alignItems: 'center', gap: '6px',
                    padding: '8px 14px', borderRadius: '8px', border: '1px solid #fca5a5',
                    background: '#fef2f2', color: '#dc2626', fontWeight: '600',
                    fontSize: '13px', cursor: isProcessing ? 'wait' : 'pointer'
                  }}
                >
                  <RotateCcw size={15} /> Önceki Hale Geri Al
                </button>
              )}
            </div>
          );
        })()}
      </div>
    </div>
  );
}
