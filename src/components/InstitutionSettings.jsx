import React, { useState, useEffect } from 'react';
import { Building2, Save } from 'lucide-react';
import { toast } from 'react-hot-toast';
import { setItem } from '../lib/storage';

export default function InstitutionSettings() {
  const [kurumAdi, setKurumAdi] = useState('Sinop İl Tarım ve Orman Müdürlüğü');
  const [subeAdi, setSubeAdi] = useState('Balıkçılık ve Su Ürünleri Şube Müdürlüğü');

  useEffect(() => {
    try {
      const saved = JSON.parse(localStorage.getItem('kurumAyarlari') || '{}');
      if (saved.kurumAdi) setKurumAdi(saved.kurumAdi);
      if (saved.subeAdi) setSubeAdi(saved.subeAdi);
    } catch (e) {}
  }, []);

  const handleSave = (e) => {
    e.preventDefault();
    const payload = {
      kurumAdi: kurumAdi.trim(),
      subeAdi: subeAdi.trim(),
      updatedAt: new Date().toISOString(),
    };
    setItem('kurumAyarlari', JSON.stringify(payload));
    toast.success('Kurum ve şube bilgileri kaydedildi.');
  };

  return (
    <div style={{ maxWidth: '640px', margin: '0 auto', display: 'flex', flexDirection: 'column', gap: '20px' }}>
      <div style={{ background: 'white', borderRadius: '16px', padding: '20px 24px', border: '1px solid #e2e8f0', boxShadow: '0 2px 6px rgba(0,0,0,0.04)', display: 'flex', alignItems: 'center', gap: '12px' }}>
        <div style={{ width: '40px', height: '40px', borderRadius: '10px', background: '#eff6ff', color: '#2563eb', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
          <Building2 size={20} />
        </div>
        <h2 style={{ margin: 0, fontSize: '20px', color: '#0f172a' }}>Kurum Ayarları</h2>
      </div>

      <form onSubmit={handleSave} style={{ background: 'white', borderRadius: '16px', padding: '24px', border: '1px solid #e2e8f0', boxShadow: '0 2px 6px rgba(0,0,0,0.04)', display: 'flex', flexDirection: 'column', gap: '18px' }}>
        <div>
          <label style={{ display: 'block', fontSize: '13.5px', fontWeight: '700', color: '#334155', marginBottom: '6px' }}>Kurum Adı</label>
          <input
            type="text"
            value={kurumAdi}
            onChange={(e) => setKurumAdi(e.target.value)}
            placeholder="Örn: Sinop İl Tarım ve Orman Müdürlüğü"
            style={{ width: '100%', padding: '11px 14px', borderRadius: '8px', border: '1px solid #cbd5e1', fontSize: '14px', boxSizing: 'border-box' }}
          />
        </div>

        <div>
          <label style={{ display: 'block', fontSize: '13.5px', fontWeight: '700', color: '#334155', marginBottom: '6px' }}>Şube / Birim Adı</label>
          <input
            type="text"
            value={subeAdi}
            onChange={(e) => setSubeAdi(e.target.value)}
            placeholder="Örn: Balıkçılık ve Su Ürünleri Şube Müdürlüğü"
            style={{ width: '100%', padding: '11px 14px', borderRadius: '8px', border: '1px solid #cbd5e1', fontSize: '14px', boxSizing: 'border-box' }}
          />
        </div>

        <div style={{ display: 'flex', justifyContent: 'flex-end' }}>
          <button
            type="submit"
            style={{
              display: 'inline-flex', alignItems: 'center', gap: '8px',
              padding: '10px 22px', borderRadius: '8px', border: 'none',
              background: '#2563eb', color: 'white', fontWeight: '700',
              fontSize: '14px', cursor: 'pointer'
            }}
          >
            <Save size={16} /> Kaydet
          </button>
        </div>
      </form>
    </div>
  );
}
