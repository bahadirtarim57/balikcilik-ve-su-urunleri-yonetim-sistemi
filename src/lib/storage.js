/**
 * Supabase destekli storage katmanı.
 * localStorage'ı hızlı cache olarak kullanır,
 * tüm değişiklikleri Supabase'e de yazar.
 * Uygulama başlarken Supabase'den yükler.
 */
import { supabase } from './supabase';

const SHARED_APP_SETTINGS_KEYS = [
  'personnelHistoryData',
  'editedPersonnelData',
  'branchPersonnelData',
  'personnelEmailData'
];

// Hangi key'leri Supabase'e kaydedelim
const SYNCED_KEYS = [
  'user_roles',
  'pendingChanges',
  'ipc_violations',
  'cezalar',
  'tutanaklar',
  'hakedisler',
  'subeler',
  'kurumAyarlari',
  'veriYonetimi',
  'themeColor',
  'mevzuat_kanun',
  'mevzuat_yonetmelik',
  'mevzuat_teblig_ticari',
  'mevzuat_teblig_amator',
  'mevzuat_meta',
  'mevzuat_by_year',
  'bsusy_personnel_data',
  'bsusy_area_permissions',
];

// Supabase'den TÜM verileri çek ve localStorage'a yaz
export async function loadFromSupabase() {
  try {
    let totalLoaded = 0;

    const { data: ipcData, error: ipcError } = await supabase
      .from('ipc_storage')
      .select('key, value');

    if (!ipcError && ipcData) {
      ipcData.forEach(({ key, value }) => {
        if (value !== null && value !== undefined) {
          localStorage.setItem(key, JSON.stringify(value));
          totalLoaded++;
        }
      });
    }

    const { data: appData, error: appError } = await supabase
      .from('app_settings')
      .select('setting_key, setting_value');

    if (!appError && appData) {
      appData.forEach(({ setting_key, setting_value }) => {
        if (SHARED_APP_SETTINGS_KEYS.includes(setting_key) && setting_value !== null && setting_value !== undefined) {
          const valueToSave = typeof setting_value === 'object' 
            ? JSON.stringify(setting_value) 
            : setting_value;
          localStorage.setItem(setting_key, valueToSave);
          totalLoaded++;
        }
      });
    }

    console.log(`✅  Supabase'den ${totalLoaded} kayıt yüklendi.`);
    window.dispatchEvent(new Event('settingsSynced'));
    return totalLoaded;
  } catch (err) {
    console.warn('Supabase bağlantı hatası:', err.message);
    return 0;
  }
}

// Tek bir key'i Supabase'e kaydet
export async function saveToSupabase(key, value) {
  if (!SYNCED_KEYS.includes(key) && !SHARED_APP_SETTINGS_KEYS.includes(key)) return;

  try {
    const parsed = typeof value === 'string' ? JSON.parse(value) : value;
    
    if (SHARED_APP_SETTINGS_KEYS.includes(key)) {
      const { error } = await supabase
        .from('app_settings')
        .upsert({ setting_key: key, setting_value: parsed }, { onConflict: 'setting_key' });
      if (error) console.warn(`Supabase kaydetme hatası (${key}):`, error.message);
    } else {
      const { error } = await supabase
        .from('ipc_storage')
        .upsert({ key, value: parsed, updated_at: new Date().toISOString() }, { onConflict: 'key' });
      if (error) console.warn(`Supabase kaydetme hatası (${key}):`, error.message);
    }
  } catch (err) {
    // JSON parse hatası vs - sessizce geç
  }
}

// localStorage.setItem'ın yerini alan wrapper
export function setItem(key, value) {
  localStorage.setItem(key, value);
  saveToSupabase(key, value); // async, beklemeden
}

// Mevcut localStorage verilerini Supabase'e yükle (ilk kurulum)
export async function uploadLocalToSupabase() {
  const ipcUploads = [];
  const appUploads = [];

  [...SYNCED_KEYS, ...SHARED_APP_SETTINGS_KEYS].forEach(key => {
    const val = localStorage.getItem(key);
    if (val) {
      try {
        const parsed = JSON.parse(val);
        if (SHARED_APP_SETTINGS_KEYS.includes(key)) {
          appUploads.push({ setting_key: key, setting_value: parsed });
        } else {
          ipcUploads.push({ key, value: parsed, updated_at: new Date().toISOString() });
        }
      } catch (e) {}
    }
  });

  if (ipcUploads.length > 0) {
    const { error } = await supabase
      .from('ipc_storage')
      .upsert(ipcUploads, { onConflict: 'key' });
    if (error) console.warn('Toplu yükleme hatası (ipc_storage):', error.message);
  }

  if (appUploads.length > 0) {
    const { error } = await supabase
      .from('app_settings')
      .upsert(appUploads, { onConflict: 'setting_key' });
    if (error) console.warn('Toplu yükleme hatası (app_settings):', error.message);
  }
  
  console.log(`✅  Kayıtlar Supabase'e yüklendi.`);
}

/**
 * PGTS'nin ortak Supabase app_settings tablosundan SADECE seçili şubenin/ilçenin
 * en güncel personel listesini salt-okunur olarak çeker.
 */
export async function fetchPgtsBranchPersonnel(targetUnitName) {
  const result = [];
  if (!targetUnitName) return result;

  const norm = (s) => String(s || '').toLocaleLowerCase('tr-TR').replace(/\s+/g, ' ').trim();
  const targetNorm = norm(targetUnitName);

  try {
    const { data: appData, error } = await supabase
      .from('app_settings')
      .select('setting_key, setting_value');

    if (error || !appData) return result;

    const map = {};
    appData.forEach(({ setting_key, setting_value }) => {
      map[setting_key] = setting_value;
    });

    const branchData = map.branchPersonnelData || {};
    const editedData = map.editedPersonnelData || {};
    const emailData = map.personnelEmailData || {};
    const deletedList = Array.isArray(map.deletedPersonnelData) ? map.deletedPersonnelData : [];
    const deletedSet = new Set(deletedList.map((d) => norm(typeof d === 'string' ? d : (d?.name || d?.adSoyad))));

    // branchPersonnelData: { "Balıkçılık ve Su Ürünleri Şube Müdürlüğü": ["Ad Soyad", ...] }
    let matchedKey = Object.keys(branchData).find((k) => norm(k) === targetNorm);
    if (!matchedKey) {
      const shortPrefix = targetNorm.split(' ')[0];
      matchedKey = Object.keys(branchData).find((k) => norm(k).includes(targetNorm) || (shortPrefix.length > 3 && norm(k).includes(shortPrefix)));
    }

    const seen = new Set();

    if (matchedKey && Array.isArray(branchData[matchedKey])) {
      branchData[matchedKey].forEach((entry) => {
        const name = typeof entry === 'string' ? entry.trim() : String(entry?.adSoyad || entry?.name || '').trim();
        if (!name || deletedSet.has(norm(name)) || seen.has(norm(name))) return;
        seen.add(norm(name));
        const edited = editedData[name] || {};
        result.push({
          id: `bsusy-${norm(name).replace(/[^a-z0-9]/g, '')}-${Date.now()}`,
          adSoyad: name,
          unvan: edited.unvan || edited.title || (typeof entry === 'object' ? (entry.unvan || entry.title) : '') || '',
          gorev: edited.gorev || edited.role || '',
          birim: matchedKey,
          email: emailData[name] || edited.email || '',
          sicil: edited.sicil || '',
        });
      });
    }

    // editedPersonnelData içinde birimi bu şube olan ve branchData'da olmayanları da yakala
    if (editedData && typeof editedData === 'object') {
      Object.entries(editedData).forEach(([name, info]) => {
        if (!info || typeof info !== 'object') return;
        const b = norm(info.birim || info.unit || '');
        if (!b || !(b === targetNorm || b.includes(targetNorm))) return;
        if (deletedSet.has(norm(name)) || seen.has(norm(name))) return;
        seen.add(norm(name));
        result.push({
          id: `bsusy-${norm(name).replace(/[^a-z0-9]/g, '')}-${Date.now()}`,
          adSoyad: name.trim(),
          unvan: info.unvan || info.title || '',
          gorev: info.gorev || info.role || '',
          birim: info.birim || info.unit || targetUnitName,
          email: emailData[name] || info.email || '',
          sicil: info.sicil || '',
        });
      });
    }
  } catch (err) {
    console.warn('PGTS personel çekme hatası:', err);
  }

  return result;
}
