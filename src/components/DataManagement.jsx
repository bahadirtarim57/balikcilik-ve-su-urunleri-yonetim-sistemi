import React, { useState, useRef } from 'react';
import { Database, FileJson, FileSpreadsheet, Upload, Cloud } from 'lucide-react';
import { uploadLocalToSupabase } from '../lib/storage';
import * as XLSX from 'xlsx';

export default function DataManagement() {
  const [supabaseSyncStatus, setSupabaseSyncStatus] = useState('');
  const restoreInputRef = useRef(null);

  const handleSupabaseSync = async () => {
    try {
      setSupabaseSyncStatus('Buluta gönderiliyor...');
      await uploadLocalToSupabase();
      setSupabaseSyncStatus('Başarılı! Veriler buluta (Supabase) yedeklendi.');
      setTimeout(() => setSupabaseSyncStatus(''), 5000);
    } catch (e) {
      setSupabaseSyncStatus('Hata: ' + e.message);
    }
  };

  const handleDownloadJSON = () => {
    try {
      const data = {};
      for (let i = 0; i < localStorage.length; i++) {
        const key = localStorage.key(i);
        data[key] = localStorage.getItem(key);
      }
      const blob = new Blob([JSON.stringify(data, null, 2)], { type: 'application/json' });
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `BSUSY_Yedek_${new Date().toISOString().split('T')[0]}.json`;
      a.click();
      URL.revokeObjectURL(url);
    } catch (e) {
      alert('Hata: ' + e.message);
    }
  };

  const handleDownloadExcel = () => {
    try {
      const wb = XLSX.utils.book_new();

      const cezalarRaw = localStorage.getItem('cezalarData_active_v4') || localStorage.getItem('cezalarData2027_v1');
      if (cezalarRaw) {
        const cezalar = JSON.parse(cezalarRaw);
        const wsCezalar = XLSX.utils.json_to_sheet(cezalar);
        XLSX.utils.book_append_sheet(wb, wsCezalar, 'Cezalar');
      }

      const personelRaw = localStorage.getItem('bsusy_personnel_data');
      if (personelRaw) {
        const personel = JSON.parse(personelRaw);
        if (Array.isArray(personel) && personel.length > 0) {
          const wsPersonel = XLSX.utils.json_to_sheet(personel);
          XLSX.utils.book_append_sheet(wb, wsPersonel, 'Personel');
        }
      }

      XLSX.writeFile(wb, `BSUSY_Veri_Yedek_${new Date().toISOString().split('T')[0]}.xlsx`);
    } catch (e) {
      alert('Hata: ' + e.message);
    }
  };

  const handleRestoreJSON = (e) => {
    const file = e.target.files[0];
    if (!file) return;

    if (!window.confirm('Uyarı: Mevcut tüm ayarlarınız, yükleyeceğiniz dosyadaki ayarlarla değiştirilecektir. Onaylıyor musunuz?')) {
      e.target.value = '';
      return;
    }

    const reader = new FileReader();
    reader.onload = (event) => {
      try {
        const data = JSON.parse(event.target.result);
        for (const key in data) {
          localStorage.setItem(key, data[key]);
        }
        alert('Ayarlar başarıyla geri yüklendi! Sayfa yenilenecektir.');
        window.location.reload();
      } catch (error) {
        alert('Dosya okuma hatası: Geçersiz JSON formatı.');
      }
    };
    reader.readAsText(file);
    e.target.value = '';
  };

  return (
    <div style={{ maxWidth: '900px', margin: '0 auto', display: 'flex', flexDirection: 'column', gap: '20px' }}>
      <div style={{ background: 'white', borderRadius: '16px', padding: '20px 24px', border: '1px solid #e2e8f0', boxShadow: '0 2px 6px rgba(0,0,0,0.04)', display: 'flex', alignItems: 'center', gap: '12px' }}>
        <div style={{ width: '40px', height: '40px', borderRadius: '10px', background: '#eff6ff', color: '#2563eb', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
          <Database size={20} />
        </div>
        <div>
          <h2 style={{ margin: 0, fontSize: '20px', color: '#0f172a' }}>Veri Yedekleme</h2>
          <p style={{ margin: '2px 0 0', fontSize: '13px', color: '#64748b' }}>Sistem verilerini buluta yedekleyin veya bilgisayarınıza indirin.</p>
        </div>
      </div>

      <div style={{ background: 'white', borderRadius: '16px', padding: '24px', border: '1px solid #e2e8f0', boxShadow: '0 2px 6px rgba(0,0,0,0.04)', display: 'flex', flexDirection: 'column', gap: '16px' }}>
        <div style={{ display: 'flex', flexWrap: 'wrap', gap: '12px' }}>
          <button
            onClick={handleSupabaseSync}
            style={{
              display: 'inline-flex', alignItems: 'center', gap: '8px',
              padding: '11px 18px', borderRadius: '10px', border: 'none',
              background: '#2563eb', color: 'white', fontWeight: '600',
              fontSize: '13.5px', cursor: 'pointer'
            }}
          >
            <Cloud size={16} /> Tüm Ayarları Buluta (Supabase) Gönder
          </button>

          <button
            onClick={handleDownloadJSON}
            style={{
              display: 'inline-flex', alignItems: 'center', gap: '8px',
              padding: '11px 18px', borderRadius: '10px', border: '1px solid #cbd5e1',
              background: '#f8fafc', color: '#334155', fontWeight: '600',
              fontSize: '13.5px', cursor: 'pointer'
            }}
          >
            <FileJson size={16} /> Yedek İndir (.json)
          </button>

          <button
            onClick={handleDownloadExcel}
            style={{
              display: 'inline-flex', alignItems: 'center', gap: '8px',
              padding: '11px 18px', borderRadius: '10px', border: '1px solid #a7f3d0',
              background: '#ecfdf5', color: '#047857', fontWeight: '600',
              fontSize: '13.5px', cursor: 'pointer'
            }}
          >
            <FileSpreadsheet size={16} /> Yedek İndir (Excel)
          </button>

          <input
            ref={restoreInputRef}
            type="file"
            accept=".json"
            onChange={handleRestoreJSON}
            style={{ display: 'none' }}
          />
          <button
            onClick={() => restoreInputRef.current?.click()}
            style={{
              display: 'inline-flex', alignItems: 'center', gap: '8px',
              padding: '11px 18px', borderRadius: '10px', border: '1px solid #cbd5e1',
              background: 'white', color: '#334155', fontWeight: '600',
              fontSize: '13.5px', cursor: 'pointer'
            }}
          >
            <Upload size={16} /> Yedekten Yükle (.json)
          </button>
        </div>

        {supabaseSyncStatus && (
          <div style={{ padding: '10px 14px', borderRadius: '8px', background: supabaseSyncStatus.startsWith('Hata') ? '#fef2f2' : '#f0fdf4', color: supabaseSyncStatus.startsWith('Hata') ? '#dc2626' : '#15803d', fontSize: '13px', fontWeight: '600' }}>
            {supabaseSyncStatus}
          </div>
        )}
      </div>
    </div>
  );
}
