import React from 'react';
import {
    Activity,
    Search,
    Shield,
    BookOpen,
    Layers,
    Terminal,
    Cpu,
    Settings,
    Zap,
    Trophy,
    Command,
    Box,
    Network,
    Radio
} from 'lucide-react';

interface SidebarProps {
    activeTab: string;
    setActiveTab: (tab: any) => void;
}

export const Sidebar: React.FC<SidebarProps> = ({ activeTab, setActiveTab }) => {
    const items = [
        { id: 'emergent', name: 'Recursive Matrix', icon: <Cpu className="w-5 h-5" />, category: 'Control' },
        { id: 'logs', name: 'Live Stream', icon: <Zap className="w-5 h-5" />, category: 'Control' },
        { id: 'metrics', name: 'Performance', icon: <Activity className="w-5 h-5" />, category: 'Control' },
        { id: 'rpc', name: 'RPC Console', icon: <Command className="w-5 h-5" />, category: 'Control' },
        { id: 'shell', name: 'Virtualized Shell', icon: <Terminal className="w-5 h-5" />, category: 'Control' },
        { id: 'cascade', name: 'Cascade Monitor', icon: <Radio className="w-5 h-5" />, category: 'Control' },
        { id: 'exploration', name: 'Forensics', icon: <Search className="w-5 h-5" />, category: 'Analysis' },
        { id: 'audit', name: 'Audit Reports', icon: <Box className="w-5 h-5" />, category: 'Analysis' },
        { id: 'leaderboard', name: 'Leaderboard', icon: <Trophy className="w-5 h-5" />, category: 'Analysis' },
        { id: 'patches', name: 'Patch Atlas', icon: <Layers className="w-5 h-5" />, category: 'Analysis' },
        { id: 'sentinel-keys', name: 'Sentinel Hub', icon: <Shield className="w-5 h-5" />, category: 'Security' },
        { id: 'copilot', name: 'Copilot Unchained', icon: <Zap className="w-5 h-5" />, category: 'Security' },
        { id: 'docs', name: 'Protocol Docs', icon: <BookOpen className="w-5 h-5" />, category: 'Intelligence' },
        { id: 'trace', name: 'Raw Trace', icon: <Terminal className="w-5 h-5" />, category: 'Intelligence' },
        { id: 'cortex', name: 'Cortex Monitor', icon: <Cpu className="w-5 h-5" />, category: 'Intelligence' },
        { id: 'discovered-api', name: 'Exhumed API', icon: <Network className="w-5 h-5" />, category: 'Intelligence' },
    ];

    const categories = Array.from(new Set(items.map(i => i.category)));

    return (
        <div className="w-72 h-screen flex flex-col bg-[#020617]/80 backdrop-blur-2xl border-r border-slate-800/50 sticky top-0 overflow-y-auto">
            <div className="p-8">
                <h1 className="text-2xl font-black tracking-tighter text-white flex items-center gap-3">
                    <div className="w-8 h-8 rounded-lg bg-blue-600 flex items-center justify-center shadow-lg shadow-blue-500/20">
                        <Settings className="w-5 h-5 text-white animate-spin-slow" />
                    </div>
                    LENS <span className="text-blue-500 text-xs font-mono font-medium border border-blue-500/30 px-1.5 py-0.5 rounded ml-auto">V29</span>
                </h1>
            </div>

            <div className="flex-1 px-4 space-y-8 pb-8">
                {categories.map(cat => (
                    <div key={cat} className="space-y-2">
                        <h3 className="px-4 text-[11px] font-bold uppercase tracking-[0.2em] text-slate-500/80">
                            {cat}
                        </h3>
                        <div className="space-y-1">
                            {items.filter(i => i.category === cat).map(item => (
                                <button
                                    key={item.id}
                                    onClick={() => setActiveTab(item.id)}
                                    className={`w-full flex items-center gap-3 px-4 py-3 rounded-xl text-sm font-medium transition-all duration-300 group ${activeTab === item.id
                                        ? 'bg-blue-600/10 text-blue-400 border border-blue-500/20 shadow-[0_0_15px_rgba(59,130,246,0.1)]'
                                        : 'text-slate-400 hover:text-slate-100 hover:bg-slate-800/50 hover:border-slate-700/50 border border-transparent'
                                        }`}
                                >
                                    <div className={`${activeTab === item.id ? 'text-blue-500' : 'text-slate-500 group-hover:text-slate-300'} transition-colors`}>
                                        {item.icon}
                                    </div>
                                    <span className="flex-1 text-left">{item.name}</span>
                                    {activeTab === item.id && (
                                        <div className="w-1.5 h-1.5 rounded-full bg-blue-500 animate-pulse shadow-[0_0_8px_rgba(59,130,246,0.8)]" />
                                    )}
                                </button>
                            ))}
                        </div>
                    </div>
                ))}
            </div>

            <div className="p-6 border-t border-slate-800/50 mx-4 mb-4 rounded-2xl bg-slate-900/40 mt-auto">
                <div className="flex items-center gap-3 mb-3">
                    <div className="w-10 h-10 rounded-full bg-gradient-to-tr from-slate-800 to-slate-700 border border-slate-700 flex items-center justify-center text-xs font-bold text-slate-300">
                        TX
                    </div>
                    <div className="flex flex-col">
                        <span className="text-xs font-bold text-white uppercase tracking-tight">Toxic</span>
                        <span className="text-[10px] text-slate-500 font-mono">ROOT.MASTER</span>
                    </div>
                </div>
                <div className="w-full h-1 bg-slate-800 rounded-full overflow-hidden">
                    <div className="w-3/4 h-full bg-blue-500 shadow-[0_0_8px_rgba(59,130,246,0.5)]" />
                </div>
                <div className="flex justify-between mt-2 text-[10px] font-mono text-slate-600 uppercase">
                    <span>Integrity</span>
                    <span>99.9%</span>
                </div>
            </div>
        </div>
    );
};
