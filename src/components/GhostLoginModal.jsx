import React, { useState, useEffect } from 'react';
import { Users, ChevronRight } from 'lucide-react';
import { useAuth } from '../context/AuthContext';
import { sortPersonnelByHierarchy } from '../utils/hierarchy';

export default function GhostLoginModal({ isOpen, onClose, selectedUnitType, selectedUnit, selectedDistrict }) {
  const { impersonate } = useAuth();
  const [ghostSearch, setGhostSearch] = useState('');
  const [ghostPersonnelList, setGhostPersonnelList] = useState([]);

  const activeTargetUnit =
    selectedUnitType === 'İlçe'
      ? (selectedDistrict ? `${selectedDistrict} İlçe Tarım ve Orman Müdürlüğü` : '')
      : (selectedUnitType === 'Şube' ? (selectedUnit || '') : '');

  useEffect(() => {
    if (!isOpen) return;
    setGhostSearch('');
    if (!activeTargetUnit) {
      setGhostPersonnelList([]);
      return;
    }
    try {
      const saved = JSON.parse(localStorage.getItem('bsusy_personnel_data') || '[]');
      if (Array.isArray(saved)) {
        const norm = (s) => String(s || '').replace(/\u00a0/g, ' ').toLocaleLowerCase('tr-TR').replace(/\s+/g, ' ').trim();
        const targetNorm = norm(activeTargetUnit);
        const targetShort = targetNorm
          .replace(' ilçe tarım ve orman müdürlüğü', '')
          .replace(' ilçe tarım müdürlüğü', '')
          .trim();

        const unitMatched = saved.filter((p) => {
          const u = norm(p.birim || p.unit || '');
          if (!u) return false;
          if (u === targetNorm || u.includes(targetNorm) || targetNorm.includes(u)) return true;
          if (targetShort && targetShort.length >= 3 && u.includes(targetShort)) return true;
          return false;
        });
        setGhostPersonnelList(sortPersonnelByHierarchy(unitMatched));
      } else {
        setGhostPersonnelList([]);
      }
    } catch (e) {
      setGhostPersonnelList([]);
    }
  }, [isOpen, activeTargetUnit]);

  if (!isOpen) return null;

  const handleGhostLogin = (person) => {
    const pName = person.adSoyad || person.name;
    const activeUnit = person.birim || person.unit || '';

    if (window.confirm(`${pName} adlı personelin hesabına giriş yapmak üzeresiniz. Onaylıyor musunuz?`)) {
      impersonate({
        email: person.email || 'personel@tarimorman.gov.tr',
        role: person.title || 'Personel',
        name: pName,
        adSoyad: pName,
        originalName: pName,
        unit: activeUnit,
        sicil: person.sicil || '',
        impersonated: true,
      });
      onClose();
      window.location.reload();
    }
  };

  const q = ghostSearch.toLocaleLowerCase('tr-TR').trim();
  const filteredList = ghostPersonnelList.filter((p) => {
    if (!q) return true;
    const nameStr = String(p.adSoyad || p.name || '').toLocaleLowerCase('tr-TR');
    const titleStr = String(p.unvan || p.title || p.profession || '').toLocaleLowerCase('tr-TR');
    return nameStr.includes(q) || titleStr.includes(q);
  });

  return (
    <div
      className="modal-overlay"
      style={{
        position: 'fixed',
        top: 0,
        left: 0,
        right: 0,
        bottom: 0,
        backgroundColor: 'rgba(0,0,0,0.6)',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        zIndex: 9999,
        backdropFilter: 'blur(4px)',
      }}
    >
      <div
        className="modal-content glass-panel"
        style={{
          width: '480px',
          maxWidth: '92%',
          maxHeight: '80vh',
          display: 'flex',
          flexDirection: 'column',
          background: 'white',
          borderRadius: '12px',
          padding: 0,
          overflow: 'hidden',
          boxShadow: '0 25px 50px -12px rgba(0,0,0,0.25)',
        }}
      >
        <div style={{ padding: '18px 20px', background: '#1e293b', color: 'white', display: 'flex', alignItems: 'center', gap: '12px' }}>
          <div style={{ background: 'rgba(255,255,255,0.1)', padding: '8px', borderRadius: '8px' }}>
            <Users size={22} color="#38bdf8" />
          </div>
          <div>
            <h3 style={{ margin: 0, fontSize: '17px', fontWeight: '600' }}>Kimliğine Bürün</h3>
            <p style={{ margin: 0, fontSize: '12.5px', opacity: 0.8, marginTop: '2px' }}>
              Yerine geçmek istediğiniz şube personelini seçin.
            </p>
          </div>
        </div>

        <div style={{ padding: '14px 16px', borderBottom: '1px solid #e2e8f0', background: '#f8fafc' }}>
          <input
            type="text"
            placeholder="Personel Ara..."
            value={ghostSearch}
            onChange={(e) => setGhostSearch(e.target.value)}
            style={{
              width: '100%',
              padding: '10px 14px',
              borderRadius: '8px',
              border: '1px solid #cbd5e1',
              fontSize: '14px',
              outline: 'none',
              boxSizing: 'border-box',
            }}
          />
        </div>

        <div style={{ overflowY: 'auto', flex: 1, padding: '8px 12px' }}>
          {filteredList.map((person, idx) => (
            <div
              key={person.id || idx}
              style={{
                display: 'flex',
                justifyContent: 'space-between',
                alignItems: 'center',
                padding: '11px 12px',
                borderBottom: '1px solid #f1f5f9',
                gap: '10px',
              }}
            >
              <div>
                <div style={{ fontWeight: '600', color: '#1e293b', fontSize: '14px' }}>
                  {person.adSoyad || person.name}
                </div>
                <div style={{ fontSize: '12px', color: '#64748b', marginTop: '2px' }}>
                  {person.unvan || person.title || person.profession || 'Personel'}
                  {person.birim || person.unit ? ` • ${person.birim || person.unit}` : ''}
                </div>
              </div>
              <button
                onClick={() => handleGhostLogin(person)}
                style={{
                  background: '#0ea5e9',
                  color: 'white',
                  border: 'none',
                  padding: '6px 12px',
                  borderRadius: '6px',
                  fontSize: '13px',
                  fontWeight: '500',
                  cursor: 'pointer',
                  display: 'flex',
                  alignItems: 'center',
                  gap: '4px',
                  whiteSpace: 'nowrap',
                }}
              >
                Giriş Yap <ChevronRight size={14} />
              </button>
            </div>
          ))}
          {filteredList.length === 0 && (
            <div style={{ textAlign: 'center', padding: '36px 20px', color: '#64748b', fontSize: '13.5px' }}>
              {!activeTargetUnit
                ? 'Lütfen önce üst bardan Birim (Şube/İlçe) ve Şube/İlçe Adını seçin.'
                : ghostPersonnelList.length === 0
                  ? `"${activeTargetUnit}" için kayıtlı personel bulunamadı. Detaylı Yetki Matrisi bölümünden "Personelleri Getir" butonuna basın.`
                  : 'Aramanızla eşleşen personel bulunamadı.'}
            </div>
          )}
        </div>

        <div style={{ padding: '14px 16px', borderTop: '1px solid #e2e8f0', background: '#f8fafc', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
          <span style={{ fontSize: '12px', color: '#64748b' }}>Toplam {filteredList.length} personel</span>
          <button
            onClick={onClose}
            style={{
              padding: '8px 18px',
              borderRadius: '6px',
              border: '1px solid #cbd5e1',
              background: 'white',
              color: '#475569',
              cursor: 'pointer',
              fontWeight: '500',
            }}
          >
            Vazgeç
          </button>
        </div>
      </div>
    </div>
  );
}
