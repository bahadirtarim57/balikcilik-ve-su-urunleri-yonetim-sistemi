import React, { useState, useEffect } from 'react';
import { NavLink } from 'react-router-dom';
import { Presentation, Home, Fish, Archive, BookOpen, Calculator, Settings, Users, Scale, PieChart, Shield, LogOut, UserCog, Database, FileText, Rocket, TrendingUp, Ship, CheckCircle, AlertTriangle, MapPin, Building2, FileBadge, ChevronDown, ChevronUp, Globe } from 'lucide-react';
import { getMinistryName, PERSONELLER } from '../utils/excelData';
import { toast } from 'react-hot-toast';
import { useAuth } from '../context/AuthContext';
import GhostLoginModal from './GhostLoginModal';
import { defaultSections, IconMap } from '../utils/menuConfig';
import { DragDropContext, Droppable, Draggable } from '@hello-pangea/dnd';



const Sidebar = ({ selectedCity, selectedUnit, currentUser, setCurrentUser, isMobileMenuOpen, setIsMobileMenuOpen }) => {
  const { originalAdminUser, stopImpersonating, logout } = useAuth();
  const [isGhostLoginModalOpen, setIsGhostLoginModalOpen] = useState(false);
  const ministryName = getMinistryName();
  const [personnelList, setPersonnelList] = useState([]);
  const [userRoles, setUserRoles] = useState({});
  const [rolePermissions, setRolePermissions] = useState({});
  const [isPublishing, setIsPublishing] = useState(false);
  const [modulePermissions, setModulePermissions] = useState({});
  const [isTouchDevice, setIsTouchDevice] = useState(false);
  
  const [expandedSections, setExpandedSections] = useState({});

  useEffect(() => {
    setIsTouchDevice(window.matchMedia("(pointer: coarse)").matches || 'ontouchstart' in window);
  }, []);

  const toggleSection = (id) => {
    setExpandedSections(prev => ({ ...prev, [id]: !prev[id] }));
  };
  
  const [sections, setSections] = useState(() => {
    const saved = localStorage.getItem('sidebar_config_v5');
    if (saved) {
      try { 
        let parsed = JSON.parse(saved); 
        const hasOldRuhsat = parsed.some(s => s.items && s.items.some(i => i.id === '/ruhsat/deniz'));
        if (hasOldRuhsat) return defaultSections;
        
        // Auto-merge missing items & deduplicate
        // 1. Remove duplicates (keep the ones in user's custom sections over the default ones if possible, 
        // actually we'll just keep the LAST occurrence to preserve items moved downwards)
        let seenIds = new Set();
        for (let i = parsed.length - 1; i >= 0; i--) {
            parsed[i].items = parsed[i].items.filter(item => {
                if (seenIds.has(item.id)) return false;
                seenIds.add(item.id);
                return true;
            }).reverse();
        }
        parsed.forEach(p => p.items.reverse()); // restore original order inside sections
        
        // 2. Add missing items
        defaultSections.forEach(ds => {
          let ps = parsed.find(p => p.id === ds.id);
          
          ds.items.forEach(di => {
             let existsAnywhere = false;
             let existingItem = null;
             for (let section of parsed) {
                 let found = section.items.find(pi => pi.id === di.id);
                 if (found) {
                     existsAnywhere = true;
                     existingItem = found;
                     break;
                 }
             }
             
             if (!existsAnywhere) {
                 if (ps) {
                     ps.items.push(di);
                 } else {
                     // Create section if not exists
                     let newSection = parsed.find(p => p.id === ds.id);
                     if (!newSection) {
                         newSection = { ...ds, items: [] };
                         const ipcIndex = parsed.findIndex(p => p.id === 'section-ipc'); if (ds.id === 'section-mevzuat' && ipcIndex !== -1) { parsed.splice(ipcIndex, 0, newSection); } else { parsed.push(newSection); }
                     }
                     newSection.items.push(di);
                 }
             } else if (existingItem) {
                 existingItem.label = di.label;
                 existingItem.iconName = di.iconName;
             }
          });
        });
        
        // Save cleaned version back so duplicates are gone from localStorage too
        localStorage.setItem('sidebar_config_v5', JSON.stringify(parsed));
        
        return parsed;
      } catch (e) { return defaultSections; }
    }
    return defaultSections;
  });

  const handlePublish = async () => {
    if (!window.confirm("Sitenin yeni sürümünü Vercel'da yayınlamak istediğinize emin misiniz? Bu işlem 20-30 saniye sürebilir.")) return;
    setIsPublishing(true);
      const publishToast = toast.loading("Sistem derleniyor ve yayınlanıyor... Lütfen bekleyin.");
    try {
      const res = await fetch('/api/publish', { method: 'POST' });
      const data = await res.json();
      if (data.success) {
        toast.success('Site başarıyla yayınlandı! Tüm değişiklikler canlıda.', { id: publishToast });
      } else {
        toast.error("Yayınlama hatası: " + data.error, { id: publishToast });
      }
    } catch (err) {
      toast.error("Yayınlama başlatılamadı. Sunucu bağlantısını kontrol edin.", { id: publishToast });
    } finally {
      setIsPublishing(false);
    }
  };

  useEffect(() => {
    const localPersonnel = JSON.parse(localStorage.getItem('personnel_data') || '[]');
    const excelPersonnel = PERSONELLER || [];
    const merged = [...localPersonnel];
    excelPersonnel.forEach(ep => {
      const pName = ep.adSoyad || ep.name;
      const exists = merged.find(mp => (mp.sicil === ep.sicil && ep.sicil) || (mp.adSoyad || mp.name) === pName);
      if (!exists) {
        merged.push({ ...ep, adSoyad: pName, birim: ep.birim || ep.unit, unvan: ep.unvan || ep.title });
      }
    });
    setPersonnelList(merged);

    const savedRoles = JSON.parse(localStorage.getItem('user_roles') || '{}');
    setUserRoles(savedRoles);

    const mData = localStorage.getItem('bsusy_area_permissions') || localStorage.getItem('modulePermissionsData');
    if (mData) {
      try { setModulePermissions(JSON.parse(mData)); } catch(e) {}
    }
    const reloadAreaPerms = () => { const d = localStorage.getItem('bsusy_area_permissions'); if (d) { try { setModulePermissions(JSON.parse(d)); } catch(e) {} } };
    window.addEventListener('permissionsUpdated', reloadAreaPerms);
    window.addEventListener('settingsSynced', reloadAreaPerms);
    if (false) {
    }

    const savedPermissions = JSON.parse(localStorage.getItem('role_permissions') || 'null');
    if (savedPermissions) {
      setRolePermissions(savedPermissions);
    } else {
      const formRoutes = ['/formlar/idari-para-cezasi', '/formlar/el-koyma', '/formlar/mulkiyetin-kamuya-gecirilmesi', '/formlar/denetim-formu'];
      setRolePermissions({
        'Genel Koordinatör': ['/', '/cezalar', '/kanun-maddeleri', '/hesaplama', '/arsiv', '/raporlar', '/personel', '/ayarlar', '/rol-atamalari', '/yetki-matrisi', '/yeniden-degerlendirme', '/ruhsat', ...formRoutes],
        'Yetkili Yönetici': ['/', '/cezalar', '/kanun-maddeleri', '/hesaplama', '/arsiv', '/raporlar', '/personel', '/ayarlar', '/rol-atamalari', '/yetki-matrisi', '/yeniden-degerlendirme', '/ruhsat', ...formRoutes],
        'İl Müdürü': ['/', '/cezalar', '/kanun-maddeleri', '/hesaplama', '/arsiv', '/raporlar', '/personel', ...formRoutes],
        'İl Müdür Yardımcısı': ['/', '/cezalar', '/kanun-maddeleri', '/hesaplama', '/arsiv', '/raporlar', '/personel', ...formRoutes],
        'Şube Müdürü': ['/', '/cezalar', '/kanun-maddeleri', '/hesaplama', '/arsiv', '/raporlar', '/personel', ...formRoutes],
        'İlçe Müdürü': ['/', '/cezalar', '/kanun-maddeleri', '/hesaplama', '/arsiv', '/raporlar', '/personel', ...formRoutes],
        'Birim Sorumlusu': ['/', '/cezalar', '/kanun-maddeleri', '/hesaplama', '/arsiv', '/raporlar', '/veri-yonetimi', '/personel', '/rol-atamalari', '/yeniden-degerlendirme', ...formRoutes],
        'Personel': ['/', '/cezalar', '/kanun-maddeleri', '/hesaplama', '/arsiv', ...formRoutes]
      });
    }
  }, []);

  const realRole = currentUser?.sicil === 'admin' ? 'Genel Koordinatör' : (userRoles[currentUser?.sicil || currentUser?.adSoyad] || 'Personel');
  const currentRole = currentUser?.impersonated ? currentUser.role : realRole;
  const isViewingAsPersonel = !!originalAdminUser;
  const isManager = realRole !== 'Personel';

  const hasAccess = (menuId, sectionId) => {
    if (currentRole === 'Genel Koordinatör') return true;

    const pName = currentUser?.originalName || currentUser?.name || currentUser?.adSoyad;
    const perms = modulePermissions[pName] || {};
    if (perms.tumu) return true;

    if (menuId === '/') return false;
    if (menuId === '/brifing') return !!perms.brifing;

    if (sectionId === 'section-genel' && !menuId) return !!perms.brifing;
    if (sectionId === 'section-ruhsat' || (menuId && menuId.startsWith('/ruhsat'))) return !!perms.ruhsat;
    if (sectionId === 'section-stok' || menuId === '/stok-tespiti') return !!perms.kaynak;
    if (sectionId === 'section-tesis' || ['/tesis-yonetimi', '/sunum-modu', '/harita-radar'].includes(menuId)) return !!perms.yetistiricilik;

    if (sectionId === 'section-mevzuat') {
      if (!menuId || menuId === '/ipc-kitapcik') return !!perms.mevzuat || !!perms.el_kitabi;
      return !!perms.mevzuat;
    }

    if (sectionId === 'section-ipc') {
      if (!menuId) return !!perms.avcilik || !!perms.istatistik;
      if (menuId === '/raporlar' || menuId === '/arsiv') return !!perms.istatistik || !!perms.avcilik;
      return !!perms.avcilik;
    }

    if (sectionId === 'section-ayarlar') {
      return !!perms.ayarlar;
    }

    return false;
  };

  const handleAdminReset = () => {
    logout();
  };

  const toggleViewMode = () => {
    if (isViewingAsPersonel) {
      stopImpersonating();
      toast.success('Yönetici görünümüne dönüldü.', { icon: '👍' });
    }
  };


  // Auto-expand logic if user has exactly 1 core task
  useEffect(() => {
    let coreCount = 0;
    let singleCoreId = null;
    
    sections.forEach(sec => {
      if (sec.id !== 'section-genel' && sec.id !== 'section-ayarlar') {
        const visibleItems = sec.items ? sec.items.filter(item => hasAccess(item.id, sec.id)) : [];
        if (visibleItems.length > 0 || currentRole === 'Genel Koordinatör') {
          coreCount++;
          singleCoreId = sec.id;
        }
      }
    });

    if (coreCount === 1 && singleCoreId) {
      setExpandedSections(prev => {
        if (!prev[singleCoreId]) {
            return { ...prev, [singleCoreId]: true };
        }
        return prev;
      });
    }
  }, [sections, currentRole, personnelList]);

  const onDragEnd = (result) => {
    const { source, destination, type } = result;
    if (!destination) return;
    
    if (type === 'section') {
      const newSections = Array.from(sections);
      const [removed] = newSections.splice(source.index, 1);
      newSections.splice(destination.index, 0, removed);
      setSections(newSections);
      localStorage.setItem('sidebar_config_v5', JSON.stringify(newSections));
      return;
    }
    
    // Type is item, moving between lists
    const sourceSectionIndex = sections.findIndex(s => s.id === source.droppableId);
    const destSectionIndex = sections.findIndex(s => s.id === destination.droppableId);
    
    if (sourceSectionIndex !== -1 && destSectionIndex !== -1) {
      const newSections = JSON.parse(JSON.stringify(sections));
      const sourceItems = newSections[sourceSectionIndex].items;
      const destItems = newSections[destSectionIndex].items;
      
      const [removed] = sourceItems.splice(source.index, 1);
      destItems.splice(destination.index, 0, removed);
      
      setSections(newSections);
      localStorage.setItem('sidebar_config_v5', JSON.stringify(newSections));
    }
  };

  return (
    <aside className={`sidebar ${isMobileMenuOpen ? 'mobile-open' : ''}`}>
      <div className="sidebar-header" style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', textAlign: 'center', padding: '24px 16px', borderBottom: '1px solid #e5e7eb', marginBottom: '10px' }}>
        <div style={{ background: '#dcfce7', padding: '12px 20px', borderRadius: '16px', display: 'inline-flex', alignItems: 'center', justifyContent: 'center', marginBottom: '16px', boxShadow: '0 4px 6px -1px rgba(16, 185, 129, 0.1)', gap: '8px' }}>
          <Fish size={28} color="#059669" />
          <Scale size={28} color="#059669" />
        </div>
        <div style={{ fontSize: '11px', fontWeight: '800', color: '#059669', letterSpacing: '0.5px', marginBottom: '4px', textTransform: 'uppercase' }}>
          {ministryName}
        </div>
        <div style={{ fontSize: '12px', color: '#475569', fontWeight: '600', marginBottom: '16px' }}>
          {selectedCity ? `${selectedCity} İl Tarım ve Orman Müdürlüğü` : 'İl Seçilmedi'}
        </div>
        
        <div style={{ width: '40px', height: '2px', background: '#10b981', marginBottom: '12px' }}></div>

        <div style={{ fontSize: '16px', fontWeight: '800', color: '#0f172a', lineHeight: '1.3', letterSpacing: '0.5px', textAlign: 'center' }}>
          BALIKÇILIK VE SU ÜRÜNLERİ ŞUBESİ<br/>YÖNETİM SİSTEMİ
        </div>
      </div>
      
      <div className="sidebar-scrollable" style={{ flex: 1, overflowY: 'auto' }}>
        {currentRole === 'Genel Koordinatör' ? (
          <DragDropContext onDragEnd={onDragEnd}>
            <Droppable droppableId="board" type="section">
              {(provided) => (
                <div ref={provided.innerRef} {...provided.droppableProps}>
                  {sections.map((section, index) => {
                    const visibleItems = section.items ? section.items.filter(item => hasAccess(item.id, section.id)) : [];
                    if (visibleItems.length === 0 && currentRole !== 'Genel Koordinatör') return null;
  
                    return (
                      <Draggable key={section.id} draggableId={section.id} index={index} isDragDisabled={isTouchDevice || currentRole !== 'Genel Koordinatör'}>
                        {(providedSection, snapshotSection) => (
                          <div 
                            ref={providedSection.innerRef} 
                            {...providedSection.draggableProps} 
                            className="nav-section" 
                            style={{ 
                              marginTop: index === 0 ? '0' : '4px',
                              ...providedSection.draggableProps.style,
                              opacity: snapshotSection.isDragging ? 0.8 : 1
                            }}
                          >
                            <div 
                                className="nav-section-title" 
                                style={{ marginBottom: expandedSections[section.id] ? '4px' : '0', display: 'flex', justifyContent: 'space-between', alignItems: 'center', background: expandedSections[section.id] ? '#f8fafc' : 'transparent', borderRadius: '8px', transition: 'all 0.2s', border: expandedSections[section.id] ? '1px solid #e2e8f0' : '1px solid transparent', overflow: 'hidden' }}
                              >
                                <div style={{ flex: 1, display: 'flex', justifyContent: 'space-between', alignItems: 'center', cursor: 'pointer', padding: '10px 12px' }} onClick={() => toggleSection(section.id)}>
                                  <span>{section.title}</span>
                                  {expandedSections[section.id] ? <ChevronUp size={16} /> : <ChevronDown size={16} />}
                                </div>
                                {currentRole === 'Genel Koordinatör' && (
                                  <div {...providedSection.dragHandleProps} style={{ padding: '10px', cursor: 'grab', color: '#cbd5e1' }}>
                                    <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><line x1="8" y1="6" x2="21" y2="6"></line><line x1="8" y1="12" x2="21" y2="12"></line><line x1="8" y1="18" x2="21" y2="18"></line><line x1="3" y1="6" x2="3.01" y2="6"></line><line x1="3" y1="12" x2="3.01" y2="12"></line><line x1="3" y1="18" x2="3.01" y2="18"></line></svg>
                                  </div>
                                )}
                              </div>
                            
                            <Droppable droppableId={section.id} type="item">
                              {(providedList, snapshotList) => (
                                <div 
                                  ref={providedList.innerRef} 
                                  {...providedList.droppableProps}
                                  style={{
                                    minHeight: expandedSections[section.id] ? '20px' : '0px',
                                    height: expandedSections[section.id] ? 'auto' : '0px',
                                    overflow: 'hidden',
                                    background: snapshotList.isDraggingOver ? 'rgba(0,0,0,0.02)' : 'transparent',
                                    borderRadius: '8px',
                                    transition: 'height 0.2s ease-in-out'
                                  }}
                                >
                                  {expandedSections[section.id] && visibleItems.map((item, i) => {
                                    const IconComponent = IconMap[item.iconName] || FileText;
                                    return (
                                      <Draggable key={item.id} draggableId={item.id} index={i} isDragDisabled={isTouchDevice || currentRole !== 'Genel Koordinatör'}>
                                        {(providedItem, snapshotItem) => (
                                          <div
                                            ref={providedItem.innerRef}
                                            {...providedItem.draggableProps}
                                            {...providedItem.dragHandleProps}
                                            style={{
                                              ...providedItem.draggableProps.style,
                                              marginBottom: '2px'
                                            }}
                                          >
                                            <NavLink 
                                              to={item.link} 
                                              className={({isActive}) => isActive ? "nav-item active" : "nav-item"} 
                                              end={item.link === '/'}
                                              onClick={() => { if(isMobileMenuOpen) setIsMobileMenuOpen(false); }}
                                              style={{
                                                
                                                boxShadow: snapshotItem.isDragging ? '0 5px 10px rgba(0,0,0,0.1)' : 'none',
                                                cursor: 'grab'
                                              }}
                                            >
                                              <IconComponent size={18} />
                                              <span>{item.label}</span>
                                            </NavLink>
                                          </div>
                                        )}
                                      </Draggable>
                                    );
                                  })}
                                  {providedList.placeholder}
                                </div>
                              )}
                            </Droppable>
                          </div>
                        )}
                      </Draggable>
                    );
                  })}
                  {provided.placeholder}
                </div>
              )}
            </Droppable>
          </DragDropContext>
        ) : (
          <div>
            {sections.map((section, index) => {
              const visibleItems = section.items ? section.items.filter(item => hasAccess(item.id, section.id)) : [];
              if (visibleItems.length === 0) return null;
              
              return (
                <div key={section.id} className="nav-section" style={{ marginTop: index === 0 ? '0' : '4px' }}>
                  <div 
                    className="nav-section-title" 
                    style={{ marginBottom: expandedSections[section.id] ? '4px' : '0', display: 'flex', justifyContent: 'space-between', alignItems: 'center', background: expandedSections[section.id] ? '#f8fafc' : 'transparent', borderRadius: '8px', transition: 'all 0.2s', border: expandedSections[section.id] ? '1px solid #e2e8f0' : '1px solid transparent', overflow: 'hidden' }}
                  >
                    <div style={{ flex: 1, display: 'flex', justifyContent: 'space-between', alignItems: 'center', cursor: 'pointer', padding: '10px 12px' }} onClick={() => toggleSection(section.id)}>
                      <span>{section.title}</span>
                      {expandedSections[section.id] ? <ChevronUp size={16} /> : <ChevronDown size={16} />}
                    </div>
                  </div>
                  
                  <div style={{ minHeight: expandedSections[section.id] ? '20px' : '0px', height: expandedSections[section.id] ? 'auto' : '0px', overflow: 'hidden', background: 'transparent', borderRadius: '8px', transition: 'height 0.2s ease-in-out' }}>
                    {expandedSections[section.id] && visibleItems.map((item, i) => {
                      const IconComponent = IconMap[item.iconName] || FileText;
                      return (
                        <div key={item.id} style={{ marginBottom: '2px' }}>
                          <NavLink 
                            to={item.link} 
                            className={({isActive}) => isActive ? "nav-item active" : "nav-item"} 
                            end={item.link === '/'}
                            onClick={() => { if(isMobileMenuOpen) setIsMobileMenuOpen(false); }}
                          >
                            <IconComponent size={18} />
                            <span>{item.label}</span>
                          </NavLink>
                        </div>
                      );
                    })}
                  </div>
                </div>
              );
            })}
          </div>
        )}
      </div>
      
      <div className="sidebar-footer" style={{ borderTop: '1px solid #e5e7eb', padding: '16px' }}>
        <div style={{ background: '#f8fafc', borderRadius: '12px', padding: '12px', border: '1px solid #e2e8f0' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '12px', marginBottom: '12px' }}>
            <div style={{ width: '36px', height: '36px', borderRadius: '50%', background: '#4f46e5', color: 'white', display: 'flex', alignItems: 'center', justifyContent: 'center', fontWeight: 600, fontSize: '14px' }}>
              {currentUser?.adSoyad?.substring(0, 2)?.toUpperCase() || 'SY'}
            </div>
            <div style={{ flex: 1, overflow: 'hidden' }}>
              <div style={{ fontSize: '13px', fontWeight: 700, color: '#1e293b', whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis' }}>
                {currentUser?.adSoyad || currentUser?.name || 'Sistem Yöneticisi'}
              </div>
              <div style={{ fontSize: '11px', color: '#64748b', fontWeight: 600 }}>
                {currentRole}
              </div>
            </div>
          </div>
          
          {isViewingAsPersonel && (
            <button onClick={toggleViewMode} style={{ width: '100%', background: '#3b82f6', border: 'none', padding: '6px 0', borderRadius: '6px', fontSize: '12px', fontWeight: 600, color: 'white', cursor: 'pointer', marginBottom: '6px' }}>
              Yönetici Görünümüne Dön
            </button>
          )}

          {isManager && !isViewingAsPersonel && (
            <button onClick={() => setIsGhostLoginModalOpen(true)} style={{ width: '100%', background: 'linear-gradient(135deg, #f3e8ff 0%, #e9d5ff 100%)', border: '1px solid #d8b4fe', padding: '6px 0', borderRadius: '6px', fontSize: '12px', fontWeight: 600, color: '#9333ea', cursor: 'pointer', marginBottom: '6px' }}>
              Personel Olarak Görün
            </button>
          )}
          
          <button onClick={handleAdminReset} style={{ width: '100%', background: 'white', border: '1px solid #e2e8f0', padding: '6px 0', borderRadius: '6px', fontSize: '12px', fontWeight: 600, color: '#ef4444', cursor: 'pointer', display: 'flex', alignItems: 'center', justifyContent: 'center', gap: '6px', marginBottom: '6px' }}>
            <LogOut size={14} /> Güvenli Çıkış
          </button>
          
          {window.location.hostname === 'localhost' && (
              <div style={{ display: 'flex', flexDirection: 'column', gap: '8px' }}>
                <button onClick={() => window.open('https://balikcilik-ve-su-urunleri-yonetim-s.vercel.app', '_blank')} style={{ width: '100%', background: '#3b82f6', border: 'none', padding: '8px 0', borderRadius: '6px', fontSize: '12px', fontWeight: 600, color: 'white', cursor: 'pointer', display: 'flex', alignItems: 'center', justifyContent: 'center', gap: '6px', transition: 'all 0.2s' }}>
                  <Globe size={14} /> CANLI SİTEYE GİT
                </button>
            <button onClick={handlePublish} disabled={isPublishing} style={{ width: '100%', background: isPublishing ? '#94a3b8' : '#10b981', border: 'none', padding: '8px 0', borderRadius: '6px', fontSize: '12px', fontWeight: 600, color: 'white', cursor: isPublishing ? 'wait' : 'pointer', display: 'flex', alignItems: 'center', justifyContent: 'center', gap: '6px', transition: 'all 0.2s' }}>
              <Rocket size={14} className={isPublishing ? "animate-pulse" : ""} />
              {isPublishing ? 'YAYINLANIYOR...' : 'SİTEYİ YAYINLA'}
            </button>
            </div>
          )}
        </div>
      </div>
      
      <GhostLoginModal isOpen={isGhostLoginModalOpen} onClose={() => setIsGhostLoginModalOpen(false)} />
    </aside>
  );
};

export default Sidebar;

