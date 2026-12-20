/**
 * Supabase destekli storage katmanı.
 * localStorage'ı hızlı cache olarak kullanır,
 * tüm değişiklikleri Supabase'e de yazar.
 * Uygulama başlarken Supabase'den yükler.
 */
import { supabase } from './supabase';
import { sortPersonnelByHierarchy } from '../utils/hierarchy';
import { PERSONELLER } from '../utils/excelData';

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
 * PGTS'nin ortak Supabase app_settings tablosundan SADECE seçili şubede/ilçede
 * AN İTİBARIYLA AKTİF olan personelleri çeker ve hiyerarşik olarak sıralar.
 * Silinmiş (isDeleted) veya görevden ayrılmış / başka birime transfer olmuş kayıtlar elenir.
 */
export async function fetchPgtsBranchPersonnel(targetUnitName) {
  const result = [];
  if (!targetUnitName) return result;

  const norm = (s) => String(s || '').replace(/\u00a0/g, ' ').toLocaleLowerCase('tr-TR').replace(/\s+/g, ' ').trim();
  const targetNorm = norm(targetUnitName);
  const targetShort = targetNorm
    .replace(' ilçe tarım ve orman müdürlüğü', '')
    .replace(' ilçe tarım müdürlüğü', '')
    .trim();

  const matchesUnit = (unitStr) => {
    const u = norm(unitStr);
    if (!u) return false;
    if (u === targetNorm || u.includes(targetNorm) || targetNorm.includes(u)) return true;
    if (targetShort && targetShort.length >= 3 && u.includes(targetShort)) return true;
    return false;
  };

  const parseDate = (dStr) => {
    if (!dStr) return null;
    const s = String(dStr).trim();
    if (!s) return null;
    if (s.includes('-')) {
      const parts = s.split('-');
      if (parts.length === 3) return new Date(Number(parts[0]), Number(parts[1]) - 1, Number(parts[2]));
    }
    if (s.includes('.')) {
      const parts = s.split('.');
      if (parts.length === 3) return new Date(Number(parts[2]), Number(parts[1]) - 1, Number(parts[0]));
    }
    return null;
  };

  const today = new Date();
  today.setHours(0, 0, 0, 0);

  const isActiveRecord = (rec) => {
    if (!rec || typeof rec !== 'object') return false;
    const start = parseDate(rec.baslangic);
    const end = parseDate(rec.ayrilis);
    if (start && start > today) return false;
    if (end && end < today) return false;
    return true;
  };

  try {
    const { data: appData, error } = await supabase
      .from('app_settings')
      .select('setting_key, setting_value')
      .in('setting_key', [
        'editedPersonnelData',
        'personnelHistoryData',
        'personnelEmailData',
        'sicilNoMap',
        'deletedPersonnelData',
      ]);

    if (error || !appData) return result;

    const map = {};
    appData.forEach(({ setting_key, setting_value }) => {
      let val = setting_value;
      if (typeof val === 'string') {
        try { val = JSON.parse(val); } catch (e) {}
      }
      map[setting_key] = val;
    });

    const editedData = map.editedPersonnelData || {};
    const historyData = map.personnelHistoryData || {};
    const emailData = map.personnelEmailData || {};
    const sicilMap = map.sicilNoMap || {};
    const deletedList = Array.isArray(map.deletedPersonnelData) ? map.deletedPersonnelData : [];
    const deletedSet = new Set(deletedList.map((d) => norm(typeof d === 'string' ? d : (d?.name || d?.adSoyad))));

    // Statik PERSONELLER tablosundan hızlı erişim haritası (sicil / unvan / meslek tamamlayıcı)
    const staticMap = {};
    (PERSONELLER || []).forEach((p) => {
      if (p?.name) staticMap[norm(p.name)] = p;
    });

    // Tüm aday isimleri topla: historyData + editedData + PERSONELLER
    const candidateNames = new Map(); // normName -> displayName
    const registerName = (n) => {
      const clean = String(n || '').replace(/\u00a0/g, ' ').trim();
      if (!clean) return;
      const k = norm(clean);
      if (!candidateNames.has(k)) candidateNames.set(k, clean);
    };

    Object.keys(historyData).forEach(registerName);
    Object.keys(editedData).forEach(registerName);
    (PERSONELLER || []).forEach((p) => registerName(p?.name));

    const findObjByName = (obj, name) => {
      if (!obj || typeof obj !== 'object') return undefined;
      if (obj[name] !== undefined) return obj[name];
      const nKey = norm(name);
      const foundKey = Object.keys(obj).find((k) => norm(k) === nKey);
      return foundKey !== undefined ? obj[foundKey] : undefined;
    };

    candidateNames.forEach((displayName, normName) => {
      if (deletedSet.has(normName)) return;

      const edited = findObjByName(editedData, displayName) || {};
      if (edited.isDeleted === true) return;

      const baseP = staticMap[normName] || {};
      const hist = findObjByName(historyData, displayName);

      let activeInTarget = false;
      let matchedUnitName = targetUnitName;

      if (Array.isArray(hist)) {
        // Geçmiş dizisi varsa sadece an itibarıyla aktif olan kayıt kontrol edilir
        if (hist.length === 0) return;
        const activeEntry = hist.find((h) => matchesUnit(h?.unit) && isActiveRecord(h));
        if (activeEntry) {
          activeInTarget = true;
          matchedUnitName = activeEntry.unit || targetUnitName;
        }
      } else {
        // Geçmiş dizisi yoksa edited veya statik birim kontrol edilir
        const fallbackUnit = edited.unit || edited.birim || baseP.unit || '';
        if (matchesUnit(fallbackUnit)) {
          const end = parseDate(edited.ayrilis);
          if (!end || end >= today) {
            activeInTarget = true;
            matchedUnitName = fallbackUnit || targetUnitName;
          }
        }
      }

      if (!activeInTarget) return;

      const finalName = String(edited.name || displayName).replace(/\u00a0/g, ' ').trim();
      const title = edited.title || edited.gorev || baseP.title || '';
      const profession = edited.profession || edited.unvan || baseP.profession || '';
      const sicil = edited.sicilNo || edited.sicil || edited.contact || findObjByName(sicilMap, displayName) || baseP.contact || '';
      const emailObj = findObjByName(emailData, displayName);
      const email = (typeof emailObj === 'string' ? emailObj : emailObj?.email) || edited.email || '';

      result.push({
        id: `bsusy-${normName.replace(/[^a-z0-9]/g, '')}`,
        adSoyad: finalName,
        name: finalName,
        title,
        profession,
        unvan: title ? (profession ? `${title} • ${profession}` : title) : profession,
        birim: matchedUnitName,
        unit: matchedUnitName,
        sicil,
        email,
      });
    });
  } catch (err) {
    console.warn('PGTS personel çekme hatası:', err);
  }

  return sortPersonnelByHierarchy(result);
}

/**
 * Giriş anında PGTS'nin ortak Supabase app_settings -> personnelEmailData verisini
 * ve BSÜSY personel/yetki listesini anlık olarak çeker (önbellek gecikmesini sıfırlar).
 */
export async function syncPgtsEmailDataFromSupabase() {
  try {
    const [{ data: appRows }, { data: ipcRows }] = await Promise.all([
      supabase
        .from('app_settings')
        .select('setting_key, setting_value')
        .in('setting_key', ['personnelEmailData', 'editedPersonnelData']),
      supabase
        .from('ipc_storage')
        .select('key, value')
        .in('key', ['bsusy_personnel_data', 'bsusy_area_permissions']),
    ]);

    if (appRows) {
      appRows.forEach(({ setting_key, setting_value }) => {
        if (setting_value !== null && setting_value !== undefined) {
          const strVal = typeof setting_value === 'string' ? setting_value : JSON.stringify(setting_value);
          localStorage.setItem(setting_key, strVal);
        }
      });
    }

    if (ipcRows) {
      ipcRows.forEach(({ key, value }) => {
        if (value !== null && value !== undefined) {
          const strVal = typeof value === 'string' ? value : JSON.stringify(value);
          localStorage.setItem(key, strVal);
        }
      });
    }
  } catch (err) {
    console.warn('Anlık şifre senkronizasyonu hatası:', err);
  }
}

/**
 * BSÜSY'de şifre değiştirildiğinde/sıfırlandığında PGTS ile ortak
 * Supabase app_settings -> personnelEmailData kaydını güvenli şekilde günceller.
 */
export async function savePgtsPasswordToSupabase(personnelName, email, passwordHash) {
  let emailData = {};
  try {
    const { data } = await supabase
      .from('app_settings')
      .select('setting_value')
      .eq('setting_key', 'personnelEmailData')
      .maybeSingle();

    if (data?.setting_value) {
      emailData = typeof data.setting_value === 'string'
        ? JSON.parse(data.setting_value)
        : { ...data.setting_value };
    } else {
      emailData = JSON.parse(localStorage.getItem('personnelEmailData') || '{}');
    }
  } catch (e) {
    try {
      emailData = JSON.parse(localStorage.getItem('personnelEmailData') || '{}');
    } catch (_) {}
  }

  if (!emailData[personnelName]) emailData[personnelName] = {};
  if (email) emailData[personnelName].email = email;
  emailData[personnelName].passwordHash = passwordHash;

  localStorage.setItem('personnelEmailData', JSON.stringify(emailData));

  try {
    await supabase
      .from('app_settings')
      .upsert(
        { setting_key: 'personnelEmailData', setting_value: emailData },
        { onConflict: 'setting_key' }
      );
  } catch (err) {
    console.warn('Supabase şifre kaydetme hatası:', err);
  }
}
