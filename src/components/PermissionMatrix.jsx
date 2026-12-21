import React, { useState, useEffect } from 'react';
import { Shield, Save, Download, UserPlus, Trash2, Search } from 'lucide-react';
import { toast } from 'react-hot-toast';
import { setItem, fetchPgtsBranchPersonnel } from '../lib/storage';
import { sortPersonnelByHierarchy } from '../utils/hierarchy';

export const BSUSY_AREAS = [
  { key: 'tumu', label: 'Tümü' },
  { key: 'avcilik', label: 'Avcılık' },
  { key: 'yetistiricilik', label: 'Yetiştiricilik' },
  { key: 'kaynak', label: 'Kaynak Yönetimi' },
  { key: 'ruhsat', label: 'Ruhsat' },
  { key: 'barinak', label: 'Barınak' },
  { key: 'istatistik', label: 'İstatistik & Arşiv' },
  { key: 'brifing', label: 'Brifing' },
  { key: 'el_kitabi', label: 'İPC El Kitabı' },
  { key: 'mevzuat', label: '1380 Mevzuat' },
  { key: 'ayarlar', label: 'Sistem Ayarları' },
];

const ALL_AREA_KEYS = BSUSY_AREAS.filter((a) => a.key !== 'tumu').map((a) => a.key);

export default function PermissionMatrix({ selectedCity, selectedUnitType, selectedUnit, selectedDistrict }) {
  const [personnel, setPersonnel] = useState([]);
  const [permissions, setPermissions] = useState({});
  const [searchTerm, setSearchTerm] = useState('');
  const [isFetching, setIsFetching] = useState(false);
  const [showAddRow, setShowAddRow] = useState(false);
  const [newPerson, setNewPerson] = useState({ adSoyad: '', unvan: '' });

  const activeTargetUnit =
    selectedUnitType === 'İlçe'
      ? (selectedDistrict ? `${selectedDistrict} İlçe Tarım ve Orman Müdürlüğü` : '')
      : (selectedUnitType === 'Şube' ? (selectedUnit || '') : '');

  useEffect(() => {
    const loadData = () => {
      try {
        const savedP = JSON.parse(localStorage.getItem('bsusy_personnel_data') || '[]');
        if (Array.isArray(savedP)) setPersonnel(sortPersonnelByHierarchy(savedP));
      } catch (e) {}
      try {
        const savedPerm = JSON.parse(localStorage.getItem('bsusy_area_permissions') || '{}');
        if (savedPerm && typeof savedPerm === 'object') setPermissions(savedPerm);
      } catch (e) {}
    };
    loadData();
    window.addEventListener('settingsSynced', loadData);
    return () => window.removeEventListener('settingsSynced', loadData);
  }, []);

  const persistAll = (nextPersonnel, nextPerms) => {
    setItem('bsusy_personnel_data', JSON.stringify(nextPersonnel));
    setItem('bsusy_area_permissions', JSON.stringify(nextPerms));
    window.dispatchEvent(new Event('permissionsUpdated'));
  };

  const normStr = (s) => String(s || '').replace(/\u00a0/g, ' ').toLocaleLowerCase('tr-TR').replace(/\s+/g, ' ').trim();

  const belongsToActiveUnit = (p) => {
    if (!activeTargetUnit) return false;
    const targetNorm = normStr(activeTargetUnit);
    const targetShort = targetNorm
      .replace(' ilçe tarım ve orman müdürlüğü', '')
      .replace(' ilçe tarım müdürlüğü', '')
      .trim();
    const u = normStr(p?.birim || p?.unit || '');
    if (!u) return false;
    if (u === targetNorm || u.includes(targetNorm) || targetNorm.includes(u)) return true;
    if (selectedUnitType === 'İlçe' && targetShort.length >= 3 && u.includes(targetShort)) return true;
    return false;
  };

  const handleFetchFromPgts = async () => {
    if (!activeTargetUnit) {
      toast.error('Lütfen önce üst bardan Birim (Şube/İlçe) ve Şube/İlçe Adını seçin.');
      return;
    }

    setIsFetching(true);
    const tId = toast.loading(`${activeTargetUnit} personelleri getiriliyor...`);
    try {
      const fetched = await fetchPgtsBranchPersonnel(activeTargetUnit);
      if (!fetched || fetched.length === 0) {
        toast.error(`"${activeTargetUnit}" için PGTS'de kayıtlı personel bulunamadı. İsterseniz elle ekleyebilirsiniz.`, { id: tId });
        return;
      }

      const fetchedNormSet = new Set(fetched.map((fp) => normStr(fp.adSoyad)));

      // Diğer birimlerin kayıtlı personellerini koru; sadece seçili birimi yenile
      const otherUnitsPersonnel = personnel.filter((mp) => !belongsToActiveUnit(mp));
      const currentUnitManual = personnel.filter(
        (mp) => belongsToActiveUnit(mp) && mp.isManual && !fetchedNormSet.has(normStr(mp.adSoyad))
      );
      const nextList = sortPersonnelByHierarchy([...otherUnitsPersonnel, ...fetched, ...currentUnitManual]);

      const activeNameSet = new Set(nextList.map((p) => p.adSoyad));
      const nextPerms = {};
      Object.entries(permissions).forEach(([k, v]) => {
        if (activeNameSet.has(k)) nextPerms[k] = v;
      });

      setPersonnel(nextList);
      setPermissions(nextPerms);
      persistAll(nextList, nextPerms);
      toast.success(`${activeTargetUnit}: ${fetched.length} aktif personel hiyerarşik sırayla getirildi.`, { id: tId });
    } catch (err) {
      toast.error('Personeller getirilirken hata oluştu: ' + err.message, { id: tId });
    } finally {
      setIsFetching(false);
    }
  };

  const handleToggleArea = (personName, areaKey) => {
    setPermissions((prev) => {
      const current = { ...(prev[personName] || {}) };
      if (areaKey === 'tumu') {
        const nextVal = !current.tumu;
        current.tumu = nextVal;
        ALL_AREA_KEYS.forEach((k) => {
          current[k] = nextVal;
        });
      } else {
        current[areaKey] = !current[areaKey];
        current.tumu = ALL_AREA_KEYS.every((k) => !!current[k]);
      }
      return { ...prev, [personName]: current };
    });
  };

  const handleSaveMatrix = () => {
    persistAll(personnel, permissions);
    toast.success('Detaylı Yetki Matrisi kaydedildi ve uygulandı.');
  };

  const handleAddPerson = () => {
    if (!activeTargetUnit) {
      toast.error('Lütfen önce üst bardan Birim (Şube/İlçe) ve Şube/İlçe Adını seçin.');
      return;
    }
    const name = newPerson.adSoyad.trim();
    if (!name) {
      toast.error('Lütfen personel adını girin.');
      return;
    }
    if (personnel.some((p) => normStr(p.adSoyad) === normStr(name) && belongsToActiveUnit(p))) {
      toast.error('Bu personel bu birimde zaten listede var.');
      return;
    }
    const unvanVal = newPerson.unvan.trim();
    const nextList = sortPersonnelByHierarchy([
      ...personnel,
      {
        id: `bsusy-${Date.now()}`,
        adSoyad: name,
        name,
        title: unvanVal,
        profession: unvanVal,
        unvan: unvanVal,
        birim: activeTargetUnit,
        unit: activeTargetUnit,
        isManual: true,
      },
    ]);
    setPersonnel(nextList);
    persistAll(nextList, permissions);
    setNewPerson({ adSoyad: '', unvan: '' });
    setShowAddRow(false);
    toast.success(`${name} listeye eklendi.`);
  };

  const handleDeletePerson = (person) => {
    if (!window.confirm(`${person.adSoyad} yetki listesinden çıkarılsın mı?`)) return;
    const nextList = personnel.filter((p) => p.adSoyad !== person.adSoyad);
    const nextPerms = { ...permissions };
    delete nextPerms[person.adSoyad];
    setPersonnel(nextList);
    setPermissions(nextPerms);
    persistAll(nextList, nextPerms);
    toast.success(`${person.adSoyad} listeden çıkarıldı.`);
  };

  const unitPersonnel = activeTargetUnit ? personnel.filter(belongsToActiveUnit) : [];

  const filteredPersonnel = sortPersonnelByHierarchy(unitPersonnel).filter((p) => {
    if (!searchTerm.trim()) return true;
    const q = searchTerm.toLocaleLowerCase('tr-TR');
    return (
      String(p.adSoyad || '').toLocaleLowerCase('tr-TR').includes(q) ||
      String(p.unvan || '').toLocaleLowerCase('tr-TR').includes(q) ||
      String(p.birim || '').toLocaleLowerCase('tr-TR').includes(q)
    );
  });

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '20px', maxWidth: '1440px', margin: '0 auto' }}>
      {/* Üst Başlık ve İşlem Butonları */}
      <div style={{ background: 'white', borderRadius: '16px', padding: '20px 24px', border: '1px solid #e2e8f0', boxShadow: '0 2px 6px rgba(0,0,0,0.04)', display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '12px' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
          <div style={{ width: '40px', height: '40px', borderRadius: '10px', background: '#eff6ff', color: '#2563eb', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
            <Shield size={20} />
          </div>
          <div>
            <h2 style={{ margin: 0, fontSize: '20px', color: '#0f172a' }}>Detaylı Yetki Matrisi</h2>
            <div style={{ fontSize: '13px', color: '#64748b', marginTop: '2px' }}>
              {activeTargetUnit
                ? `Seçili Birim: ${selectedCity ? selectedCity + ' / ' : ''}${activeTargetUnit}`
                : 'Yukarıdan İl → Birim (Şube/İlçe) → Şube Adı seçip "Personelleri Getir" diyebilirsiniz.'}
            </div>
          </div>
        </div>

        <div style={{ display: 'flex', gap: '10px', flexWrap: 'wrap' }}>
          <button
            onClick={handleFetchFromPgts}
            disabled={isFetching}
            style={{
              display: 'inline-flex', alignItems: 'center', gap: '7px',
              padding: '10px 16px', borderRadius: '10px', border: '1px solid #bfdbfe',
              background: '#eff6ff', color: '#1d4ed8', fontWeight: '700',
              fontSize: '13px', cursor: isFetching ? 'wait' : 'pointer'
            }}
          >
            <Download size={15} /> {isFetching ? 'Getiriliyor...' : 'Personelleri Getir'}
          </button>

          <button
            onClick={() => setShowAddRow(!showAddRow)}
            style={{
              display: 'inline-flex', alignItems: 'center', gap: '7px',
              padding: '10px 16px', borderRadius: '10px', border: '1px solid #cbd5e1',
              background: 'white', color: '#334155', fontWeight: '600',
              fontSize: '13px', cursor: 'pointer'
            }}
          >
            <UserPlus size={15} /> Personel Ekle
          </button>

          <button
            onClick={handleSaveMatrix}
            style={{
              display: 'inline-flex', alignItems: 'center', gap: '7px',
              padding: '10px 20px', borderRadius: '10px', border: 'none',
              background: '#2563eb', color: 'white', fontWeight: '700',
              fontSize: '13.5px', cursor: 'pointer', boxShadow: '0 2px 6px rgba(37,99,235,0.25)'
            }}
          >
            <Save size={16} /> Matrisi Kaydet ve Uygula
          </button>
        </div>
      </div>

      {/* Elle Personel Ekleme Satırı */}
      {showAddRow && (
        <div style={{ background: 'white', borderRadius: '12px', padding: '16px 20px', border: '1px solid #bfdbfe', display: 'flex', gap: '12px', flexWrap: 'wrap', alignItems: 'center' }}>
          <input
            type="text"
            placeholder="Personel Adı Soyadı"
            value={newPerson.adSoyad}
            onChange={(e) => setNewPerson({ ...newPerson, adSoyad: e.target.value })}
            style={{ flex: 1, minWidth: '200px', padding: '9px 12px', borderRadius: '8px', border: '1px solid #cbd5e1', fontSize: '13.5px' }}
          />
          <input
            type="text"
            placeholder="Ünvan (Örn: Su Ürünleri Mühendisi)"
            value={newPerson.unvan}
            onChange={(e) => setNewPerson({ ...newPerson, unvan: e.target.value })}
            style={{ flex: 1, minWidth: '200px', padding: '9px 12px', borderRadius: '8px', border: '1px solid #cbd5e1', fontSize: '13.5px' }}
          />
          <button
            onClick={handleAddPerson}
            style={{ padding: '9px 18px', borderRadius: '8px', border: 'none', background: '#059669', color: 'white', fontWeight: '700', fontSize: '13px', cursor: 'pointer' }}
          >
            Ekle
          </button>
        </div>
      )}

      {/* Matris Tablosu */}
      <div style={{ background: 'white', borderRadius: '16px', border: '1px solid #e2e8f0', boxShadow: '0 2px 8px rgba(0,0,0,0.04)', overflow: 'hidden' }}>
        <div style={{ padding: '14px 20px', borderBottom: '1px solid #e2e8f0', display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: '12px', flexWrap: 'wrap', background: '#f8fafc' }}>
          <div style={{ position: 'relative', width: '280px' }}>
            <Search size={15} color="#94a3b8" style={{ position: 'absolute', left: '12px', top: '50%', transform: 'translateY(-50%)' }} />
            <input
              type="text"
              placeholder="Personel ara..."
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
              style={{ width: '100%', padding: '8px 12px 8px 34px', borderRadius: '8px', border: '1px solid #cbd5e1', fontSize: '13px', boxSizing: 'border-box' }}
            />
          </div>
          <span style={{ fontSize: '13px', fontWeight: '600', color: '#475569' }}>
            Toplam {filteredPersonnel.length} Personel
          </span>
        </div>

        <div style={{ overflowX: 'auto' }}>
          <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: '13px' }}>
            <thead>
              <tr style={{ background: '#f1f5f9', borderBottom: '2px solid #e2e8f0' }}>
                <th style={{ textAlign: 'left', padding: '14px 16px', fontWeight: '700', color: '#1e293b', minWidth: '210px' }}>Personel</th>
                {BSUSY_AREAS.map((area) => (
                  <th
                    key={area.key}
                    style={{
                      textAlign: 'center',
                      padding: '12px 8px',
                      fontWeight: '700',
                      fontSize: '12px',
                      color: area.key === 'tumu' ? '#1d4ed8' : '#334155',
                      background: area.key === 'tumu' ? '#eff6ff' : 'transparent',
                      minWidth: '82px'
                    }}
                  >
                    {area.label}
                  </th>
                ))}
                <th style={{ textAlign: 'center', padding: '12px 8px', width: '50px' }}>Sil</th>
              </tr>
            </thead>
            <tbody>
              {filteredPersonnel.length === 0 ? (
                <tr>
                  <td colSpan={BSUSY_AREAS.length + 2} style={{ padding: '40px 20px', textAlign: 'center', color: '#64748b' }}>
                    {!activeTargetUnit ? (
                      <>Lütfen üst bardan <strong>İl → Birim (Şube/İlçe) → Şube/İlçe Adı</strong> seçin.</>
                    ) : unitPersonnel.length === 0 ? (
                      <><strong>{activeTargetUnit}</strong> için henüz personel çekilmemiş. Yukarıdaki <strong>&quot;Personelleri Getir&quot;</strong> butonuna basın veya <strong>Personel Ekle</strong> ile ekleyin.</>
                    ) : (
                      <>Aramanızla eşleşen personel bulunamadı.</>
                    )}
                  </td>
                </tr>
              ) : (
                filteredPersonnel.map((person, idx) => {
                  const pPerms = permissions[person.adSoyad] || {};
                  return (
                    <tr key={person.id || `${person.adSoyad}-${idx}`} style={{ borderBottom: '1px solid #f1f5f9' }}>
                      <td style={{ padding: '12px 16px' }}>
                        <div style={{ fontWeight: '700', color: '#0f172a' }}>{person.adSoyad}</div>
                        <div style={{ fontSize: '11.5px', color: '#64748b' }}>
                          {[person.unvan, person.birim].filter(Boolean).join(' • ') || '-'}
                        </div>
                      </td>
                      {BSUSY_AREAS.map((area) => (
                        <td
                          key={area.key}
                          style={{
                            textAlign: 'center',
                            padding: '10px 8px',
                            background: area.key === 'tumu' ? '#f8faff' : 'transparent'
                          }}
                        >
                          <input
                            type="checkbox"
                            checked={Boolean(pPerms[area.key])}
                            onChange={() => handleToggleArea(person.adSoyad, area.key)}
                            style={{ width: '17px', height: '17px', cursor: 'pointer', accentColor: area.key === 'tumu' ? '#1d4ed8' : '#2563eb' }}
                          />
                        </td>
                      ))}
                      <td style={{ textAlign: 'center', padding: '10px 8px' }}>
                        <button
                          onClick={() => handleDeletePerson(person)}
                          title="Listeden Çıkar"
                          style={{ background: 'transparent', border: 'none', color: '#ef4444', cursor: 'pointer', padding: '4px' }}
                        >
                          <Trash2 size={16} />
                        </button>
                      </td>
                    </tr>
                  );
                })
              )}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
