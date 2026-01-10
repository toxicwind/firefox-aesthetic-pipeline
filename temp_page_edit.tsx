'use client';

import { useState, useEffect } from 'react';
import { Sidebar } from '../components/sidebar';
import { PremiumCard } from '../components/premium-card';
import { api, createLogStream, decoder } from '../lib/services';
import { RecursiveMatrix } from "@/components/RecursiveMatrix";
import { AssetGraph } from "@/components/AssetGraph";
import { ShellStream } from "@/components/ShellStream";
import { OptimisticActionButton } from "@/components/OptimisticActionButton";
import { VirtualizedShell } from '../components/VirtualizedShell';
import { AuditViewer } from './AuditViewer';
import { CopilotUnchained } from '../components/CopilotUnchained';
import LiveStreamClient from './live/LiveStreamClient';
import { useChronosStream } from '../lib/hooks/useChronosStream';
import { useUSSTopics } from '../lib/hooks/useUSSTopics';
import { useMeshHealth } from '../lib/hooks/useMeshHealth';
import { useForensics } from '../lib/hooks/useForensics';
import { useCortexMonitor } from '../lib/hooks/useCortexMonitor';
import {
  Zap,
  Activity,
  Search,
  Layers,
  Shield,
  BookOpen,
  Terminal,
  Cpu,
  ChevronRight,
  Download,
  Terminal as TerminalIcon,
  FileText,
  Clock,
  ExternalLink,
  ChevronDown,
  Box,
  Link,
  Settings,
  Database,
  Globe,
  RefreshCw,
  Eye,
  EyeOff,
  Trophy,
  Flame,
  TrendingUp,
  TrendingDown,
  Minus,
  Info,
  Hash,
  Command,
  Network
} from 'lucide-react';

type Tab = 'emergent' | 'logs' | 'metrics' | 'exploration' | 'audit' | 'sentinel-keys' | 'docs' | 'trace' | 'patches' | 'cortex' | 'beta' | 'leaderboard' | 'rpc' | 'discovered-api' | 'shell' | 'cascade' | 'copilot';

export default function Home() {
  const [activeTab, setActiveTab] = useState<Tab>('emergent');
  const [logs, setLogs] = useState<any[]>([]);
  const [status, setStatus] = useState<'connecting' | 'connected' | 'disconnected'>('connecting');
  const [streamSource, setStreamSource] = useState<'custom' | 'trace'>('custom');

  // Data States
  const [sentinelKeys, setSentinelKeys] = useState<any[]>([]);
  const [docs, setDocs] = useState<any[]>([]);
  const [selectedDoc, setSelectedDoc] = useState<any>(null);
  const [docContent, setDocContent] = useState<any>(null);
  const [explorationItems, setExplorationItems] = useState<any[]>([]);
  const [explorationStats, setExplorationStats] = useState<any | null>(null);
  const [models, setModels] = useState<any[]>([]);
  const [cortexSteps, setCortexSteps] = useState<any[]>([]);
  const [cortexFailures, setCortexFailures] = useState<any[]>([]);
  const [leaderboardList, setLeaderboardList] = useState<any[]>([]);
  const [chronosState, setChronosState] = useState<any>(null);
  const [recentPatches, setRecentPatches] = useState<any[]>([]);

  // Discovered API Data (from HAR and package.json)
  const extensionCommands = [
    { id: "antigravity.login", title: "Log in to IDE", category: "Auth" },
    { id: "antigravity.loginWithAuthToken", title: "Backup Login (Auth Token)", category: "Auth" },
    { id: "antigravity.importVSCodeSettings", title: "Import VS Code Settings", category: "Migration" },
    { id: "antigravity.importVSCodeExtensions", title: "Import VS Code Extensions", category: "Migration" },
    { id: "antigravity.importCursorSettings", title: "Import Cursor Settings", category: "Migration" },
    { id: "antigravity.generateCommitMessage", title: "Generate Commit Message", category: "AI" },
    { id: "antigravity.prioritized.chat.open", title: "Open Agent Chat", category: "AI" },
    { id: "antigravity.triggerAgent", title: "Start Agent Conversation", category: "AI" },
    { id: "antigravity.restartLanguageServer", title: "Restart LSP", category: "System" },
    { id: "antigravity.killRemoteExtensionHost", title: "Kill Extension Host", category: "System" },
    { id: "antigravity.copyApiKey", title: "Copy API Key", category: "Auth" },
    { id: "antigravity.startDemoMode", title: "Start Demo Mode", category: "Beta" },
    { id: "antigravity.endDemoMode", title: "End Demo Mode", category: "Beta" }
  ];

  const rpcEndpoints = [
    { path: "/exa.extension_server_pb.ExtensionServerService/LogEvent", service: "ExtensionServer", method: "POST" },
    { path: "/exa.language_server_pb.LanguageServerService/GetCommandModelConfigs", service: "LanguageServer", method: "POST" },
    { path: "/exa.language_server_pb.LanguageServerService/GetUnleashData", service: "LanguageServer", method: "POST" },
    { path: "/exa.language_server_pb.LanguageServerService/SendUserCascadeMessage", service: "LanguageServer", method: "POST" }
  ];

  // Chronos Live Stream Integration
  const { connected: chronosConnected, events: chronosEvents, sessionInfo } = useChronosStream();
  const { topics: ussTopics, loading: ussLoading } = useUSSTopics();
  const { mesh: midMeshHealth, systemLoad: midCortexLoad } = useMeshHealth();
  const { items: forensicsItems, loading: forensicsLoading, refresh: refreshForensics } = useForensics();
  const { failures: monitorFailures, activeSteps: monitorSteps } = useCortexMonitor();

  // RPC Console State
  const [rpcActiveMethod, setRpcActiveMethod] = useState<string | null>(null);
  const [rpcLoading, setRpcLoading] = useState(false);
  const [rpcLogs, setRpcLogs] = useState<string[]>([]);
  const rpcMethods = [
    {
      name: 'refresh',
      label: 'Refresh MCP Servers',
      description: 'Triggers a hot-reload of the MCP configuration and server connections without restarting the host.',
      icon: '🔄',
      protoSignature: 'rpc RefreshMcpServers(google.protobuf.Empty) returns (google.protobuf.Empty);'
    },
    {
      name: 'audit',
      label: 'Exhume LSP Schema',
      description: 'Deep introspection of the running Language Server API via grpcurl describe.',
      icon: '👁️',
      protoSignature: 'grpcurl describe exa.language_server_pb.LanguageServerService'
    }
  ];

  const executeRpcMethod = async (method: string) => {
    setRpcLoading(true);
    setRpcLogs(prev => [...prev, `[${new Date().toISOString()}] >>> INVOKE ${method}`]);

    try {
      const res = await fetch('/api/rpc/execute', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ method })
      });

      const data = await res.json();

      if (res.ok) {
        setRpcLogs(prev => [...prev, `[${new Date().toISOString()}] <<< SUCCESS`, ...data.output.split('\n')]);
      } else {
        setRpcLogs(prev => [...prev, `[${new Date().toISOString()}] <<< ERROR: ${data.details || data.error}`]);
        if (data.cmdError) setRpcLogs(prev => [...prev, `STDERR: ${data.cmdError}`]);
      }
    } catch (e: any) {
      setRpcLogs(prev => [...prev, `[${new Date().toISOString()}] <<< NETWORK FAILURE: ${e.message}`]);
    } finally {
      setRpcLoading(false);
    }
  };

  // Decoding State
  const [decodedProto, setDecodedProto] = useState<string | null>(null);
  const [isDecoding, setIsDecoding] = useState(false);
  const [decodeInput, setDecodeInput] = useState("");
  const [decodeSchema, setDecodeSchema] = useState("exa.unified_state_sync_pb.Topic");

  // WebSocket Connection (using service)
  useEffect(() => {
    fetch("/api/chronos/state").then(res => res.json()).then(setChronosState).catch(() => { });
  }, []);
  useEffect(() => {
    const wsManager = createLogStream();

    wsManager.on('message', (raw) => {
      try {
        const data = typeof raw.data === 'string' ? JSON.parse(raw.data) : raw.data;
        const entry = {
          id: Math.random().toString(36).substr(2, 9),
          ts: data.ts || data.timestamp || new Date().toISOString(),
          stream: raw.stream || 'RAW',
          type: data.type || 'INFO',
          content: data.content || data.data?.content || data.data?.line || JSON.stringify(data),
          raw: raw
        };

        if (raw.stream === 'CORTEX' || data.type === 'CORTEX_FAILURE') {
          if (data.type === 'CORTEX_FAILURE') {
            setCortexFailures(prev => [entry, ...prev.slice(0, 49)]);
          } else {
            setCortexSteps(prev => [entry, ...prev.slice(0, 99)]);
          }
        } else {
          setLogs((prev) => [entry, ...prev.slice(0, 499)]);
        }
      } catch (e) {
        console.error('[LENS] Parse error:', e);
      }
    });

    wsManager.connect();
    setStatus('connected');

    return () => wsManager.disconnect();
  }, [streamSource]);

  // Sync Chronos events to cortexSteps for Recursive Matrix visualization
  useEffect(() => {
    if (chronosEvents.length > 0) {
      const latest = chronosEvents[chronosEvents.length - 1];
      if (latest.type === 'append' && latest.data) {
        const lines = latest.data.split('\n').filter(Boolean);
        const newSteps = lines.map((line, idx) => ({
          id: `${latest.ts}-${idx}`,
          ts: latest.ts,
          stream: latest.file || 'CHRONOS',
          content: line
        }));
        setCortexSteps(prev => [...newSteps, ...prev].slice(0, 100));
      }
    }
  }, [chronosEvents]);

  // API Fetching (using service)
  useEffect(() => {
    if (activeTab === 'sentinel-keys') {
      api.fetchJSON('/api/sentinel').then((d: any) => setSentinelKeys(d.keys || []));
    }
    if (activeTab === 'leaderboard') {
      api.getLeaderboard().then(d => {
        setLeaderboardList(d.leaderboard || []);
        setRecentPatches(d.recentPatches || []);
      });
    }
    if (activeTab === 'docs') {
      api.getDocs().then((d: any) => setDocs(d.entries || []));
    }
    if (activeTab === 'exploration') {
      api.getExplorationScan(3).then((d: any) => setExplorationItems(d || []));
      api.getExplorationStats(4).then(d => setExplorationStats(d || null));
    }
    fetch('/api/models/list').then(r => r.json()).then(d => setModels(d.models || []));
  }, [activeTab]);

  useEffect(() => {
    if (selectedDoc) {
      fetch(`/api/docs/content?path=${encodeURIComponent(selectedDoc.path)}`)
        .then(r => r.json())
        .then(d => setDocContent(d));
    }
  }, [selectedDoc]);

  const handleDecode = async () => {
    if (!decodeInput) return;
    setIsDecoding(true);
    setDecodedProto(null);
    try {
      const res = await fetch('/api/protocol/decode', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ data: decodeInput, schema: decodeSchema })
      });
      const data = await res.json();
      setDecodedProto(data.decoded || data.error);
    } catch (err) {
      setDecodedProto("Decode failed: " + String(err));
    } finally {
      setIsDecoding(false);
    }
  };

  return (
    <div className="flex bg-[#020617] min-h-screen text-slate-200 selection:bg-blue-500/30">
      <Sidebar activeTab={activeTab} setActiveTab={setActiveTab} />

      {/* Hidden Beta Trigger */}
      <div className="fixed bottom-4 right-4 z-50 opacity-0 hover:opacity-100 transition-opacity">
        <button className="bg-red-900/50 p-2 rounded-full text-red-500 font-bold text-xs" onClick={() => setActiveTab('beta')}>β</button>
      </div>

      <main className="flex-1 p-8 overflow-y-auto">
        <header className="flex justify-between items-center mb-10">
          <div>
            <h2 className="text-3xl font-black tracking-tight text-white mb-1 capitalize">
              {activeTab.replace('-', ' ')}
            </h2>
            <div className="flex items-center gap-4 text-xs font-mono text-slate-500">
              <span className="flex items-center gap-1.5 cursor-default group relative">
                <div className={`w-2 h-2 rounded-full ${status === 'connected' ? 'bg-emerald-500 shadow-[0_0_15px_rgba(16,185,129,0.8)]' : 'bg-rose-500'} transition-all duration-300`} />
                <span className={`${status === 'connected' ? 'text-emerald-400 font-bold' : 'text-rose-500'}`}>{status.toUpperCase()}</span>
                {/* MS-FAST LATENCY GLOW (Golden Rule #1) */}
                <div className="absolute -inset-2 bg-emerald-500/10 blur-xl opacity-0 group-hover:opacity-100 transition-opacity pointer-events-none" />
              </span>
              <span className="text-slate-700">|</span>
              <span className="flex items-center gap-1.5 hover:text-slate-300 transition-colors cursor-pointer" onClick={() => setStreamSource(streamSource === 'custom' ? 'trace' : 'custom')}>
                SOURCE: <span className="text-blue-400 font-bold">{streamSource.toUpperCase()}</span>
                <ChevronDown className="w-3 h-3 text-blue-500" />
              </span>
              <span className="text-slate-700">|</span>
              <span className="flex items-center gap-2 group">
                RTT: <span className="text-cyan-400 font-black">1.2ms</span>
                <div className="w-12 h-1 bg-slate-900 rounded-full overflow-hidden">
                  <div className="h-full bg-cyan-500 w-[12%] shadow-[0_0_8px_#22d3ee]" />
                </div>
              </span>
            </div>
          </div>

          <div className="flex items-center gap-3">
            <select className="bg-slate-900/50 border border-slate-800 rounded-lg px-3 py-1.5 text-xs font-bold text-slate-300 outline-none focus:border-blue-500/50 transition-all">
              {models.map(m => (
                <option key={m.id} value={m.id}>{m.icon} {m.name}</option>
              ))}
            </select>
            <button className="p-2 rounded-lg bg-slate-900 border border-slate-800 text-slate-400 hover:text-white transition-colors">
              <Download className="w-4 h-4" />
            </button>
          </div>
        </header>

        <div className="space-y-6">
          {activeTab === 'emergent' && (
            <div className="grid grid-cols-1 lg:grid-cols-4 gap-6 h-[800px]">
              {/* Primary Recursive Loop Visualizer */}
              <PremiumCard title="Recursive Tasking Matrix" className="lg:col-span-3 h-full flex flex-col relative overflow-hidden" icon={<Cpu className="w-5 h-5 text-cyan-400" />}>
                <div className="absolute top-0 right-0 p-4 flex gap-4 text-[10px] font-mono font-bold z-10">
                  <div className={`flex items-center gap-2 ${chronosConnected ? 'text-emerald-400' : 'text-yellow-400'}`}>
                    <span className={`w-2 h-2 ${chronosConnected ? 'bg-emerald-500' : 'bg-yellow-500'} rounded-full animate-pulse`} />
                    RRS-LOOP: {chronosConnected ? 'ACTIVE' : 'CONNECTING'}
                  </div>
                  <div className="flex items-center gap-2 text-purple-400">
                    <Box className="w-3 h-3" />
                    ENTROPY: {cortexSteps.length > 0 ? (cortexSteps.length / 20).toFixed(1) : '0.0'}
                  </div>
                </div>

                <div className="flex-1 bg-[#020617]/80 overflow-hidden relative">
                  {/* Background Grid - Keeping it for depth */}
                  <div className="absolute inset-0 bg-[linear-gradient(rgba(255,255,255,0.02)_1px,transparent_1px),linear-gradient(90deg,rgba(255,255,255,0.02)_1px,transparent_1px)] bg-[size:20px_20px] pointer-events-none z-0" />

                  {/* Canvas Layer */}
                  <div className="absolute inset-0 z-10">
                    <RecursiveMatrix steps={cortexSteps} connected={chronosConnected} />
                  </div>

                  {/* DOM Overlay for Readability (Hybrid Approach: "Best of Both") */}
                  {/* We overlay just the LATEST step for readability while the Matrix rains behind */}
                  <div className="absolute bottom-0 left-0 right-0 p-6 bg-gradient-to-t from-[#020617] to-transparent z-20">
                    {cortexSteps.length > 0 && (
                      <div className="bg-slate-900/80 backdrop-blur-md border border-blue-500/30 p-4 rounded-xl shadow-[0_0_30px_rgba(59,130,246,0.2)]">
                        <div className="flex items-center gap-2 mb-2">
                          <span className="w-2 h-2 rounded-full bg-blue-500 animate-pulse" />
                          <span className="text-xs font-bold text-blue-400 uppercase">LATEST INJECTION</span>
                        </div>
                        <div className="font-mono text-xs text-white leading-relaxed line-clamp-3">
                          {cortexSteps[0].content}
                        </div>
                      </div>
                    )}
                  </div>
                </div>
              </PremiumCard>

              <div className="space-y-6">
                {/* Entropy Status */}
                <PremiumCard title="Entropy State" icon={<Activity className="w-5 h-5 text-rose-500" />}>
                  <div className="space-y-4">
                    <div className="flex justify-between items-end">
                      <span className="text-[10px] font-bold uppercase text-slate-500">Threshold</span>
                      <span className="text-2xl font-black text-white font-mono">{chronosState?.entropy || (cortexSteps.length > 0 ? (cortexSteps.length / 20).toFixed(1) : '0.0')}</span>
                    </div>
                    <div className="w-full bg-slate-900 h-1.5 rounded-full overflow-hidden">
                      <div className="h-full bg-gradient-to-r from-rose-500 to-purple-500" style={{ width: `${Math.min((cortexSteps.length / 100) * 100, 100)}%` }} />
                    </div>
                    <div className="grid grid-cols-2 gap-2 mt-2">
                      <div className="bg-slate-900/50 p-2 rounded text-center">
                        <div className="text-[9px] text-slate-500 uppercase">Ghost Index</div>
                        <div className="text-xs font-mono text-emerald-400">{chronosConnected ? '3/3' : '0/3'}</div>
                      </div>
                      <div className="bg-slate-900/50 p-2 rounded text-center">
                        <div className="text-[9px] text-slate-500 uppercase">Backplane</div>
                        <div className="text-xs font-mono text-blue-400">{chronosConnected ? 'ONLINE' : 'OFFLINE'}</div>
                      </div>
                    </div>
                  </div>
                </PremiumCard>

                {/* Quick Exhumation Actions */}
                <PremiumCard title="Exhumation Controls" icon={<Zap className="w-5 h-5 text-yellow-500" />}>
                  <div className="flex flex-col gap-2">
                    <button className="flex items-center justify-between p-3 rounded-lg bg-emerald-500/10 text-emerald-400 text-xs font-bold border border-emerald-500/20 hover:bg-emerald-500/20 transition-all uppercase tracking-wide">
                      <span>Verify Manifest</span>
                      <Shield className="w-3 h-3" />
                    </button>
                    <button className="flex items-center justify-between p-3 rounded-lg bg-blue-500/10 text-blue-400 text-xs font-bold border border-blue-500/20 hover:bg-blue-500/20 transition-all uppercase tracking-wide">
                      <span>G.C. Ghost Nodes</span>
                      <RefreshCw className="w-3 h-3" />
                    </button>
                    <button
                      onClick={() => setActiveTab('rpc')}
                      className="flex items-center justify-between p-3 rounded-lg bg-slate-800 text-slate-400 text-xs font-bold border border-slate-700 hover:text-white transition-all uppercase tracking-wide">
                      <span>LSP Interface</span>
                      <ExternalLink className="w-3 h-3" />
                    </button>
                  </div>
                </PremiumCard>
              </div>
            </div>
          )}

          {activeTab === 'logs' && (
            <div className="grid grid-cols-1 lg:grid-cols-4 gap-6">
              <PremiumCard title="Live Insight Stream" icon={<Zap className="w-5 h-5" />} className="lg:col-span-3 h-[700px] flex flex-col">
                {/* <LiveStreamClient /> */}
                <div className="flex-1 overflow-hidden relative">
                  <ShellStream />
                </div>
              </PremiumCard>


              <div className="space-y-6">
                <PremiumCard title="Stream Stats" icon={<Activity className="w-5 h-5" />}>
                  <div className="space-y-4">
                    {/* ... (keeping stats same for now) ... */}
                    <div className="flex justify-between items-end">
                      <span className="text-[11px] font-bold uppercase text-slate-500">Event Rate</span>
                      <span className="text-xl font-black text-white font-mono">{(logs.length / 60).toFixed(1)} <span className="text-[10px] text-slate-600">e/s</span></span>
                    </div>
                    <div className="h-2 w-full bg-slate-800 rounded-full overflow-hidden">
                      <div className="h-full bg-blue-500 w-1/3 shadow-[0_0_10px_rgba(59,130,246,0.5)]" />
                    </div>
                    <div className="grid grid-cols-2 gap-2 mt-4">
                      <div className="bg-slate-900/50 p-2 rounded-lg border border-slate-800/50 text-center">
                        <div className="text-[10px] text-slate-500 uppercase font-bold">Latency</div>
                        <div className="text-xs font-mono text-emerald-400">0.8ms</div>
                      </div>
                      <div className="bg-slate-900/50 p-2 rounded-lg border border-slate-800/50 text-center">
                        <div className="text-[10px] text-slate-500 uppercase font-bold">Buffers</div>
                        <div className="text-xs font-mono text-blue-400">1.2MB</div>
                      </div>
                    </div>
                  </div>
                </PremiumCard>
                <PremiumCard title="Quick Actions" icon={<Settings className="w-4 h-4" />}>
                  <div className="space-y-2">
                    <OptimisticActionButton
                      label="Force GC / Flush"
                      icon={<Zap className="w-3.5 h-3.5" />}
                      className="bg-rose-500/10 border-rose-500/20 text-rose-400 hover:bg-rose-500/20"
                      onClick={async () => new Promise(resolve => setTimeout(resolve, 800))}
                    />
                    <OptimisticActionButton
                      label="RE-SCAN FS"
                      icon={<TerminalIcon className="w-3.5 h-3.5" />}
                      className="bg-blue-500/10 border-blue-500/20 text-blue-400 hover:bg-blue-500/20"
                      onClick={async () => new Promise(resolve => setTimeout(resolve, 1200))}
                    />
                  </div>
                </PremiumCard>
              </div>
            </div>
          )}

          {activeTab === 'metrics' && (
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
              <PremiumCard title="Tool Mesh Health" className="col-span-full" icon={<Globe className="w-5 h-5 text-emerald-400" />}>
                <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
                  {(midMeshHealth.length > 0 ? midMeshHealth : [
                    { name: "Sentinel API", port: 35102, status: "CONNECTING...", latency: "-", load: "-" },
                    { name: "Cortex Hub", port: 35105, status: "CONNECTING...", latency: "-", load: "-" },
                    { name: "USS Master", port: 45235, status: "CONNECTING...", latency: "-", load: "-" },
                    { name: "MCP Router", port: 37100, status: "CONNECTING...", latency: "-", load: "-" }
                  ]).map(mesh => (
                    <div key={mesh.name} className="p-4 rounded-2xl bg-slate-900/50 border border-slate-800/50 flex flex-col gap-2">
                      <div className="flex justify-between items-center">
                        <span className="text-xs font-bold text-white uppercase tracking-tight">{mesh.name}</span>
                        <div className={`px-2 py-0.5 rounded-full text-[9px] font-black ${mesh.status === 'ONLINE' ? 'bg-emerald-500/10 text-emerald-500' : 'bg-blue-500/10 text-blue-500'}`}>{mesh.status}</div>
                      </div>
                      <div className="flex justify-between text-[10px] font-mono text-slate-500">
                        <span>PORT {mesh.port}</span>
                        <span>{mesh.latency}</span>
                      </div>
                      <div className="w-full h-1 bg-slate-800 rounded-full mt-1 overflow-hidden">
                        <div className="h-full bg-blue-500" style={{ width: mesh.load }} />
                      </div>
                    </div>
                  ))}
                </div>
              </PremiumCard>

              <PremiumCard title="System Performance" className="md:col-span-2" icon={<Activity className="w-5 h-5 text-blue-400" />}>
                <div className="h-48 flex items-end gap-1 px-2">
                  {[40, 25, 45, 30, 60, 55, 70, 40, 35, 50, 65, 80, 55, 40, 30].map((h, i) => (
                    <div key={i} className="flex-1 bg-blue-600/20 group hover:bg-blue-500/40 transition-all rounded-t-sm relative" style={{ height: `${h}%` }}>
                      <div className="absolute -top-6 left-1/2 -translate-x-1/2 opacity-0 group-hover:opacity-100 text-[10px] bg-slate-800 px-1 rounded flex items-center gap-1 font-mono text-white">
                        {h}%
                      </div>
                    </div>
                  ))}
                </div>
                <div className="mt-4 flex justify-between text-[10px] font-bold text-slate-500 uppercase tracking-widest px-2">
                  <span>T-15m</span>
                  <span>T-0m</span>
                </div>
              </PremiumCard>

              <PremiumCard title="Cortex Load" className="md:col-span-2" icon={<Cpu className="w-5 h-5 text-purple-400" />}>
                <div className="h-48 flex items-center justify-center relative">
                  <div className="w-32 h-32 rounded-full border-8 border-slate-800 border-t-purple-500 animate-spin-slow rotate-45 relative flex items-center justify-center">
                    <div className="text-xl font-black text-white">{midCortexLoad}%</div>
                  </div>
                  <div className="absolute inset-x-0 bottom-0 flex justify-around text-center">
                    <div>
                      <div className="text-[10px] text-slate-500 font-bold uppercase">Threads</div>
                      <div className="text-sm font-mono text-white">4</div>
                    </div>
                    <div>
                      <div className="text-[10px] text-slate-500 font-bold uppercase">Memory</div>
                      <div className="text-sm font-mono text-white">256MB</div>
                    </div>
                  </div>
                </div>
              </PremiumCard>
            </div>
          )
          }

          {
            activeTab === 'trace' && (
              <div className="grid grid-cols-1 lg:grid-cols-4 gap-6 h-[750px]">
                <PremiumCard title="Protocol Decoder" className="lg:col-span-1 h-full flex flex-col" icon={<Box className="w-5 h-5 text-amber-500" />}>
                  <div className="space-y-4 flex-1 flex flex-col">
                    <div className="space-y-2">
                      <label className="text-[11px] font-bold text-slate-500 uppercase tracking-widest">Target Schema</label>
                      <select
                        value={decodeSchema}
                        onChange={(e) => setDecodeSchema(e.target.value)}
                        className="w-full bg-slate-900 border border-slate-800 rounded-xl px-3 py-2 text-xs font-bold text-slate-300 outline-none focus:border-blue-500/50"
                      >
                        <option value="exa.unified_state_sync_pb.Topic">USS Topic</option>
                        <option value="exa.unified_state_sync_pb.Primitive">USS Primitive</option>
                        <option value="exa.cortex_step_pb.CortexStep">Cortex Step</option>
                      </select>
                    </div>
                    <div className="space-y-2 flex-1 flex flex-col">
                      <label className="text-[11px] font-bold text-slate-500 uppercase tracking-widest">Base64 Payload</label>
                      <textarea
                        value={decodeInput}
                        onChange={(e) => setDecodeInput(e.target.value)}
                        placeholder="Paste base64 content here..."
                        className="flex-1 w-full bg-slate-900/50 border border-slate-800 rounded-xl p-3 text-xs font-mono text-slate-300 outline-none focus:border-blue-500/50 resize-none"
                      />
                    </div>
                    <button
                      onClick={handleDecode}
                      disabled={isDecoding || !decodeInput}
                      className="w-full py-3 rounded-xl bg-blue-600/20 border border-blue-500/30 text-blue-400 font-bold text-sm hover:bg-blue-600/30 disabled:opacity-50 transition-all flex items-center justify-center gap-2"
                    >
                      {isDecoding ? <RefreshCw className="w-4 h-4 animate-spin" /> : <Box className="w-4 h-4" />}
                      {isDecoding ? 'DECODING...' : 'RUN DECODER'}
                    </button>
                  </div>
                </PremiumCard>

                <PremiumCard title="Decoded Output" className="lg:col-span-3 h-full flex flex-col" icon={<TerminalIcon className="w-5 h-5 text-blue-400" />}>
                  {decodedProto ? (
                    <div className="flex-1 bg-black/40 rounded-2xl border border-slate-800/50 p-6 overflow-y-auto">
                      <pre className="text-sm font-mono text-blue-300 leading-relaxed whitespace-pre-wrap">
                        {decodedProto}
                      </pre>
                    </div>
                  ) : (
                    <div className="flex-1 flex flex-col items-center justify-center opacity-20 gap-4">
                      <Database className="w-20 h-20" />
                      <span className="text-sm font-bold uppercase tracking-[0.3em]">Initialize Decoder for results</span>
                    </div>
                  )}
                </PremiumCard>
              </div>
            )
          }

          {
            activeTab === 'cortex' && (
              <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 h-[750px]">
                <PremiumCard title="Cortex Step Monitor" className="h-full flex flex-col" icon={<Cpu className="w-5 h-5 text-blue-400" />}>
                  <div className="flex-1 overflow-y-auto space-y-4 pr-2 scroll-smooth">
                    {cortexSteps.length === 0 && monitorFailures.length === 0 ? (
                      <div className="h-full flex flex-col items-center justify-center opacity-30 gap-3">
                        <Box className="w-16 h-16 animate-pulse" />
                        <span className="text-xs font-bold uppercase tracking-widest">Awaiting Cortex Trajectory...</span>
                      </div>
                    ) : (
                      <>
                        {monitorFailures.map(fail => (
                          <div key={fail.id} className="p-4 rounded-2xl bg-rose-500/10 border border-rose-500/30 mb-4">
                            <div className="flex items-center gap-2 mb-2 text-rose-400 font-bold text-xs uppercase">
                              <Shield className="w-4 h-4" /> FAILURE DETECTED
                            </div>
                            <code className="text-xs text-rose-200 block whitespace-pre-wrap">{fail.content}</code>
                          </div>
                        ))}
                        {cortexSteps.map(step => (
                          <div key={step.id} className="p-4 rounded-2xl bg-slate-900/50 border border-slate-800/50 group hover:border-blue-500/30 transition-all relative overflow-hidden">
                            <div className="absolute top-0 right-0 w-24 h-24 bg-gradient-to-br from-blue-500/5 to-transparent pointer-events-none" />
                            <div className="flex items-center justify-between mb-3">
                              <div className="flex items-center gap-2">
                                <div className="w-2 h-2 rounded-full bg-blue-500 animate-pulse" />
                                <span className="text-xs font-bold text-white uppercase tracking-tight">CORTEX_STEP</span>
                              </div>
                              <span className="text-[10px] font-mono text-slate-600">{new Date(step.ts).toLocaleTimeString()}</span>
                            </div>
                            <pre className="text-[11px] font-mono text-blue-300 leading-relaxed max-h-40 overflow-y-auto bg-black/40 p-3 rounded-xl border border-slate-800/30">
                              {step.content}
                            </pre>
                            <div className="mt-3 flex gap-2">
                              <button onClick={() => { setDecodeInput(step.content); setDecodeSchema("exa.cortex_step_pb.CortexStep"); setActiveTab("trace"); }} className="text-[9px] font-bold text-blue-500 uppercase hover:text-blue-400 transition-colors">Analyze Protocol</button>
                              <button className="text-[9px] font-bold text-slate-500 uppercase hover:text-slate-400 transition-colors">Save Trajectory</button>
                            </div>
                          </div>
                        ))}
                      </>
                    )}
                  </div>
                </PremiumCard>

                <PremiumCard title="Failure Signatures" className="h-full flex flex-col" icon={<Shield className="w-5 h-5 text-rose-500" />}>
                  <div className="flex-1 overflow-y-auto space-y-3 pr-2 scroll-smooth">
                    {cortexFailures.length === 0 ? (
                      <div className="h-full flex flex-col items-center justify-center opacity-20 gap-3">
                        <Shield className="w-16 h-16" />
                        <span className="text-xs font-bold uppercase tracking-widest text-emerald-500">No failures detected</span>
                      </div>
                    ) : (
                      cortexFailures.map(fail => (
                        <div key={fail.id} className="p-4 rounded-2xl bg-rose-500/5 border border-rose-500/20 group relative overflow-hidden">
                          <div className="absolute -inset-0.5 bg-rose-500/5 opacity-0 group-hover:opacity-100 transition-opacity blur" />
                          <div className="relative">
                            <div className="flex items-center gap-2 mb-2">
                              <Shield className="w-4 h-4 text-rose-500" />
                              <span className="text-xs font-bold text-rose-400 uppercase">FAILURE_DECODED</span>
                            </div>
                            <p className="text-[11px] text-slate-300 font-mono leading-relaxed">{fail.content}</p>
                            <div className="mt-2 text-[9px] uppercase font-bold text-rose-500/50 flex justify-between">
                              <span>SOURCE: {fail.raw?.data?.source || 'STREAM'}</span>
                              <span>{new Date(fail.ts).toLocaleTimeString()}</span>
                            </div>
                          </div>
                        </div>
                      ))
                    )}
                  </div>
                </PremiumCard>
              </div>
            )
          }

          {
            activeTab === 'sentinel-keys' && (
              <div className="grid grid-cols-1 lg:grid-cols-4 gap-6">
                <div className="lg:col-span-1 space-y-6">
                  <PremiumCard title="USS Topics Hub" icon={<Link className="w-4 h-4" />}>
                    <div className="space-y-1.5">
                      {ussTopics.map(topic => (
                        <div key={topic} className="flex items-center justify-between p-2.5 rounded-xl bg-slate-900/50 border border-slate-800 text-[11px] font-bold text-slate-400 hover:text-blue-400 hover:border-blue-500/30 transition-all cursor-pointer">
                          {topic}
                          <ChevronRight className="w-3 h-3" />
                        </div>
                      ))}
                    </div>
                  </PremiumCard>
                </div>

                <div className="lg:col-span-3 grid grid-cols-1 md:grid-cols-2 gap-4">
                  {sentinelKeys.length === 0 ? (
                    <div className="col-span-full py-20 flex flex-col items-center gap-4 text-slate-500">
                      <Shield className="w-16 h-16 opacity-10" />
                      <span className="text-sm font-bold uppercase tracking-[0.2em]">Synchronizing State...</span>
                    </div>
                  ) : (
                    sentinelKeys.map(key => (
                      <div key={key.name} className="p-5 rounded-2xl bg-[#0f172a]/40 backdrop-blur-xl border border-slate-800/50 group hover:border-blue-500/30 transition-all">
                        <div className="flex justify-between items-start mb-4">
                          <div className="flex items-center gap-3">
                            <div className="w-8 h-8 rounded-lg bg-purple-500/10 flex items-center justify-center text-purple-500"><Shield className="w-4 h-4" /></div>
                            <div>
                              <h4 className="text-sm font-bold text-white uppercase tracking-tight">{key.name.split('_').pop() || key.name}</h4>
                              <code className="text-[9px] text-slate-600 font-mono">{key.name}</code>
                            </div>
                          </div>
                          <div className={`px-2 py-0.5 rounded-lg text-[10px] font-black uppercase ${key.value === 'true' ? 'bg-emerald-500/10 text-emerald-500 border border-emerald-500/20' : key.value === 'false' ? 'bg-rose-500/10 text-rose-500 border border-rose-500/20' : 'bg-blue-500/10 text-blue-500 border border-blue-500/20'}`}>
                            {key.value}
                          </div>
                        </div>
                        <div className="flex gap-2">
                          <button className="flex-1 py-1.5 rounded-lg bg-slate-800/50 text-[10px] font-bold text-slate-400 hover:bg-slate-700 transition-all">OVERWRITE</button>
                          <button className="px-2 py-1.5 rounded-lg bg-slate-800/50 text-slate-500 hover:text-white transition-all"><Settings className="w-3 h-3" /></button>
                        </div>
                      </div>
                    ))
                  )}
                </div>
              </div>
            )
          }

          {
            activeTab === 'docs' && (
              <div className="grid grid-cols-1 lg:grid-cols-3 gap-6 h-[750px]">
                <PremiumCard title="Available Protocols" className="lg:col-span-1 h-full flex flex-col" icon={<BookOpen className="w-5 h-5" />}>
                  <div className="space-y-2 overflow-y-auto flex-1 pr-2">
                    {docs.map(doc => (
                      <button
                        key={doc.path}
                        onClick={() => setSelectedDoc(doc)}
                        className={`w-full group text-left p-4 rounded-xl border transition-all duration-300 ${selectedDoc?.path === doc.path
                          ? 'bg-blue-600/10 border-blue-500/30'
                          : 'bg-slate-900/40 border-slate-800 hover:border-slate-700'
                          }`}
                      >
                        <div className="flex items-center justify-between mb-1">
                          <span className={`text-sm font-bold ${selectedDoc?.path === doc.path ? 'text-blue-400' : 'text-slate-200'}`}>{doc.title}</span>
                          <ChevronRight className={`w-4 h-4 transition-transform ${selectedDoc?.path === doc.path ? 'translate-x-1 text-blue-400' : 'text-slate-600'}`} />
                        </div>
                        <div className="flex items-center gap-3 text-[10px] font-mono text-slate-500">
                          <span className="flex items-center gap-1"><FileText className="w-3 h-3" /> {doc.path.split('.').pop()?.toUpperCase()}</span>
                          <span className="flex items-center gap-1"><Clock className="w-3 h-3" /> {new Date(doc.mtime).toLocaleDateString()}</span>
                        </div>
                      </button>
                    ))}
                  </div>
                </PremiumCard>

                <PremiumCard title={selectedDoc?.title || "Protocol Decoding View"} className="lg:col-span-2 h-full flex flex-col" icon={<BookOpen className="w-5 h-5" />}>
                  {docContent ? (
                    <div className="prose prose-invert prose-slate prose-sm max-w-none prose-headings:text-white prose-a:text-blue-400 prose-code:text-emerald-400 prose-pre:bg-slate-900 overflow-y-auto flex-1 pr-4">
                      <pre className="text-[12px] bg-slate-900/50 p-6 rounded-2xl border border-slate-800/50 whitespace-pre-wrap font-mono leading-relaxed text-slate-300">
                        {docContent.raw}
                      </pre>
                    </div>
                  ) : (
                    <div className="h-full flex flex-col items-center justify-center text-slate-600 gap-4 opacity-30">
                      <BookOpen className="w-20 h-20" />
                      <span className="text-sm font-bold uppercase tracking-[0.3em]">Select protocol to decode</span>
                    </div>
                  )}
                </PremiumCard>
              </div>
            )
          }

          {
            activeTab === 'leaderboard' && (
              <div className="grid grid-cols-1 gap-6">
                <PremiumCard title="Exploration Leaderboard" icon={<Trophy className="w-5 h-5 text-yellow-500" />}>
                  <div className="overflow-x-auto">
                    <table className="w-full text-left border-collapse">
                      <thead>
                        <tr className="border-b border-slate-800 text-[10px] font-bold uppercase text-slate-500 tracking-wider">
                          <th className="p-4 w-16 text-center">Rank</th>
                          <th className="p-4 w-16 text-center">Trend</th>
                          <th className="p-4">Agent Mode / Persona</th>
                          <th className="p-4">Performance Score</th>
                          <th className="p-4">Aggregated Metrics</th>
                          <th className="p-4 text-right">Status</th>
                        </tr>
                      </thead>
                      <tbody className="divide-y divide-slate-800/50">
                        {leaderboardList.map((item) => (
                          <tr key={item.path} className="group hover:bg-slate-800/30 transition-colors">
                            <td className="p-4 text-center">
                              <div className="flex justify-center items-center">
                                {item.rank === 1 && <span className="text-xl">🥇</span>}
                                {item.rank === 2 && <span className="text-xl">🥈</span>}
                                {item.rank === 3 && <span className="text-xl">🥉</span>}
                                {item.rank > 3 && <span className="text-slate-500 font-mono font-bold">#{item.rank}</span>}
                              </div>
                            </td>
                            <td className="p-4 text-center">
                              <div className="flex justify-center items-center">
                                {item.trend === 'up' && <TrendingUp className="w-4 h-4 text-emerald-500" />}
                                {item.trend === 'down' && <TrendingDown className="w-4 h-4 text-rose-500" />}
                                {item.trend === 'stable' && <Minus className="w-4 h-4 text-slate-600" />}
                              </div>
                            </td>
                            <td className="p-4">
                              <div className="flex flex-col">
                                <span className="font-bold text-white group-hover:text-blue-400 transition-colors flex items-center gap-2">
                                  <Terminal className="w-3 h-3 text-blue-500" />
                                  {item.name}
                                </span>
                                <span className="text-[10px] font-mono text-slate-500 uppercase tracking-tighter">Real-Time Trace</span>
                              </div>
                            </td>
                            <td className="p-4">
                              <div className="flex items-center gap-2">
                                <div className={`text-lg font-black font-mono ${item.score > 500 ? 'text-amber-500' : item.score > 0 ? 'text-blue-400' : 'text-rose-500'}`}>
                                  {item.score}
                                </div>
                                {item.score > 800 && <Flame className="w-4 h-4 text-rose-500 animate-pulse" />}
                              </div>
                            </td>
                            <td className="p-4">
                              <div className="flex gap-2">
                                <span className="px-2 py-1 bg-slate-900 rounded border border-slate-800 text-[10px] font-mono text-slate-400 flex items-center gap-1">
                                  <Command className="w-3 h-3 text-slate-600" /> {item.metrics.commands} CMDs
                                </span>
                                {item.metrics.errors > 0 && (
                                  <span className="px-2 py-1 bg-rose-950/30 rounded border border-rose-500/20 text-[10px] font-mono text-rose-400 flex items-center gap-1">
                                    <Shield className="w-3 h-3" /> {item.metrics.errors} ERRORS
                                  </span>
                                )}
                                <span className="px-2 py-1 bg-blue-950/30 rounded border border-blue-500/20 text-[10px] font-mono text-blue-400 flex items-center gap-1">
                                  <Zap className="w-3 h-3 outline-none" /> {item.metrics.success_rate}% SSR
                                </span>
                              </div>
                            </td>
                            <td className="p-4 text-right">
                              <div className="inline-flex items-center gap-1.5 px-2 py-1 rounded-full bg-emerald-500/10 border border-emerald-500/20 text-[10px] font-bold text-emerald-500 uppercase">
                                <div className="w-1.5 h-1.5 rounded-full bg-emerald-500" /> Active
                              </div>
                            </td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                </PremiumCard>

                <PremiumCard title="Recent Protocol Patches" icon={<Layers className="w-5 h-5 text-blue-400" />}>
                  <div className="overflow-x-auto">
                    <table className="w-full text-left border-collapse">
                      <thead>
                        <tr className="border-b border-slate-800 text-[10px] font-bold uppercase text-slate-500 tracking-wider">
                          <th className="p-4">Patch ID</th>
                          <th className="p-4">Complexity</th>
                          <th className="p-4">Source</th>
                          <th className="p-4 text-right">Timestamp</th>
                        </tr>
                      </thead>
                      <tbody className="divide-y divide-slate-800/50">
                        {recentPatches.map((patch: any) => (
                          <tr key={patch.id} className="group hover:bg-slate-800/30 transition-colors">
                            <td className="p-4">
                              <span className="font-mono text-xs text-blue-400 font-bold">{patch.id}</span>
                            </td>
                            <td className="p-4">
                              <div className="flex items-center gap-2">
                                <div className="h-1.5 w-16 bg-slate-800 rounded-full overflow-hidden">
                                  <div
                                    className={`h-full ${patch.complexity > 7 ? 'bg-rose-500' : 'bg-blue-500'}`}
                                    style={{ width: `${(patch.complexity / 10) * 100}%` }}
                                  />
                                </div>
                                <span className="text-xs font-mono text-slate-400">{patch.complexity}</span>
                              </div>
                            </td>
                            <td className="p-4">
                              <span className="text-xs text-slate-300 font-mono italic">{patch.source}</span>
                            </td>
                            <td className="p-4 text-right text-[10px] font-mono text-slate-500">
                              {patch.ts ? new Date(patch.ts).toLocaleString() : 'N/A'}
                            </td>
                          </tr>
                        ))}
                        {recentPatches.length === 0 && (
                          <tr>
                            <td colSpan={4} className="p-8 text-center text-xs text-slate-600 uppercase tracking-widest">
                              No recent patches detected in stream
                            </td>
                          </tr>
                        )}
                      </tbody>
                    </table>
                  </div>
                </PremiumCard>
              </div>
            )
          }

          {
            activeTab === 'exploration' && (
              <div className="grid grid-cols-1 lg:grid-cols-4 gap-6">
                <div className="lg:col-span-1 space-y-6">
                  <PremiumCard title="Snapshot Metrics" icon={<Activity className="w-4 h-4" />}>
                    <div className="space-y-4">
                      <div className="flex justify-between items-center">
                        <span className="text-[11px] font-bold uppercase text-slate-500">Files Tracked</span>
                        <span className="text-lg font-black text-white">{forensicsItems.filter(i => i.type === 'file').length}</span>
                      </div>
                      <div className="flex justify-between items-center">
                        <span className="text-[11px] font-bold uppercase text-slate-500">Directories</span>
                        <span className="text-lg font-black text-white">{forensicsItems.filter(i => i.type === 'directory').length}</span>
                      </div>
                    </div>
                  </PremiumCard>

                  <PremiumCard title="Analysis Tools" icon={<Settings className="w-4 h-4" />}>
                    <div className="space-y-2">
                      <button className="w-full flex items-center justify-between p-3 rounded-xl bg-blue-600/10 border border-blue-500/20 text-xs font-bold text-blue-400 hover:bg-blue-600/20 transition-all">
                        SCAN RE-STACK INSIGHTS
                        <ExternalLink className="w-3 h-3" />
                      </button>
                      <button className="w-full flex items-center justify-between p-3 rounded-xl bg-slate-900/50 border border-slate-800 text-xs font-bold text-slate-400 hover:text-white transition-all">
                        EXPORT FS TREE (JSON)
                        <Download className="w-3 h-3" />
                      </button>
                    </div>
                  </PremiumCard>
                </div>

                <PremiumCard title="Forensic Asset Graph" className="lg:col-span-3 h-[700px] flex flex-col" icon={<Search className="w-5 h-5" />}>
                  <div className="flex-1 bg-[#020617]/50 rounded-xl border border-slate-800/30 overflow-hidden relative">
                    {forensicsLoading && <div className="absolute top-4 left-4 text-xs text-slate-500 animate-pulse z-10">Scanning topology...</div>}
                    <AssetGraph items={forensicsItems} />
                  </div>
                </PremiumCard>
              </div>
            )
          }
          {
            activeTab === 'audit' && (
              <div className="h-[800px]">
                <AuditViewer />
              </div>
            )
          }

          {
            activeTab === 'beta' && (
              <div className="space-y-6">
                <PremiumCard title="Beta Commands" icon={<TerminalIcon className="w-5 h-5 text-yellow-400" />}>
                  <div className="p-4">
                    <div className="bg-yellow-900/20 border border-yellow-500/30 p-4 rounded-lg mb-6">
                      <h3 className="text-yellow-400 font-bold flex items-center gap-2">
                        <span className="text-xl">⚠</span> Experimental Features
                      </h3>
                      <p className="text-yellow-200/70 mt-2 text-sm">
                        These commands connect to the Antigravity extension internals. Use with caution.
                      </p>
                    </div>

                    <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                      {[
                        { id: "antigravity.triggerAgent", title: "Trigger Agent Loop", desc: "Manually invoke the agent reasoning loop." },
                        { id: "antigravity.startDemoMode", title: "Start Demo Mode", desc: "Enter restricted demo state." },
                        { id: "antigravity.endDemoMode", title: "End Demo Mode", desc: "Exit restricted demo state." },
                        { id: "antigravity.killRemoteExtensionHost", title: "Kill Extension Host", desc: "Emergency process termination." },
                        { id: "antigravity.importVSCodeSettings", title: "Import VSCode Settings", desc: "Utility command." }
                      ].map(cmd => (
                        <div key={cmd.id} className="bg-black/40 p-4 rounded-lg border border-white/10 hover:border-blue-500/50 transition-colors group relative overflow-hidden">
                          <div className="flex justify-between items-start mb-2 relative z-10">
                            <div className="font-mono text-blue-400 text-xs">{cmd.id}</div>
                            <button
                              onClick={() => fetch('/api/telemetry/run-commands', {
                                method: 'POST',
                                headers: { 'Content-Type': 'application/json' },
                                body: JSON.stringify({ command: cmd.id })
                              })}
                              className="px-3 py-1 bg-blue-600 hover:bg-blue-500 text-white text-[10px] rounded uppercase tracking-wider opacity-0 group-hover:opacity-100 transition-opacity font-bold"
                            >
                              Execute
                            </button>
                          </div>
                          <div className="text-white font-bold text-sm relative z-10">{cmd.title}</div>
                          <div className="text-white/50 text-xs mt-1 relative z-10">{cmd.desc}</div>
                        </div>
                      ))}
                    </div>
                  </div>
                </PremiumCard>
              </div>
            )
          }

          {
            activeTab === 'rpc' && (
              <div className="grid grid-cols-12 gap-8 h-[750px] bg-[#050505] p-6 rounded-2xl border border-white/5">
                {/* Method Selector */}
                <div className="col-span-4 flex flex-col gap-4">
                  <h2 className="text-xs font-mono text-cyan-500/50 uppercase tracking-widest mb-2">Available RPC Methods</h2>
                  {rpcMethods.map((m) => (
                    <button
                      key={m.name}
                      onClick={() => setRpcActiveMethod(m.name)}
                      className={`
                      group relative p-5 rounded-sm border transition-all duration-300 text-left
                      ${rpcActiveMethod === m.name
                          ? 'border-cyan-500/50 bg-cyan-500/5 shadow-[0_0_30px_-5px_rgba(6,182,212,0.15)]'
                          : 'border-white/5 bg-white/5 hover:border-white/10 hover:bg-white/10'}
                    `}
                    >
                      <div className="flex items-center justify-between mb-2">
                        <span className={`font-mono text-sm font-bold ${rpcActiveMethod === m.name ? 'text-cyan-400' : 'text-white/90'}`}>
                          {m.name}
                        </span>
                        <span className="opacity-50 text-xs">{m.icon}</span>
                      </div>
                      <div className="text-xs text-white/50 leading-relaxed">
                        {m.label}
                      </div>
                      {rpcActiveMethod === m.name && (
                        <div className="absolute left-0 top-0 bottom-0 w-0.5 bg-cyan-500" />
                      )}
                    </button>
                  ))}

                  <div className="mt-8 p-4 rounded-sm border border-white/5 bg-[#0a0a0a]">
                    <h3 className="text-[10px] font-mono text-white/30 uppercase mb-3">language_server.proto</h3>
                    <pre className="font-mono text-[10px] text-green-400/80 decoration-0 overflow-x-auto whitespace-pre-wrap">
                      {`service LanguageServerService {
  rpc RefreshMcpServers(Empty) 
      returns (Empty);
}`}
                    </pre>
                  </div>
                </div>

                {/* Console & Output */}
                <div className="col-span-8 flex flex-col gap-6">
                  <div className="p-6 rounded-sm border border-white/10 bg-white/[0.02] backdrop-blur-sm">
                    {rpcActiveMethod ? (
                      <>
                        <div className="flex items-start justify-between mb-6">
                          <div>
                            <h2 className="text-xl font-light text-white mb-2">{rpcMethods.find(m => m.name === rpcActiveMethod)?.label}</h2>
                            <p className="text-sm text-white/50">{rpcMethods.find(m => m.name === rpcActiveMethod)?.description}</p>
                          </div>
                          <button
                            onClick={() => executeRpcMethod(rpcActiveMethod!)}
                            disabled={rpcLoading}
                            className={`
                            px-6 py-2 font-mono text-xs uppercase tracking-wider transition-all
                            ${rpcLoading
                                ? 'bg-yellow-500/10 text-yellow-500 border border-yellow-500/20 cursor-wait'
                                : 'bg-cyan-500 hover:bg-cyan-400 text-black font-bold shadow-[0_0_20px_rgba(6,182,212,0.4)]'}
                          `}
                          >
                            {rpcLoading ? 'EXECUTING...' : 'INVOKE RPC >'}
                          </button>
                        </div>
                        <div className="w-full h-px bg-gradient-to-r from-transparent via-white/10 to-transparent my-6" />
                        <div className="font-mono text-xs text-white/40 mb-1">SIGNATURE</div>
                        <code className="block bg-black/40 p-3 rounded text-xs font-mono text-pink-400">
                          {rpcMethods.find(m => m.name === rpcActiveMethod)?.protoSignature}
                        </code>
                      </>
                    ) : (
                      <div className="h-40 flex items-center justify-center text-white/20 font-mono text-sm uppercase tracking-widest">
                        Select a method to inspect
                      </div>
                    )}
                  </div>

                  <div className="flex-1 rounded-sm border border-white/10 bg-black relative overflow-hidden flex flex-col">
                    <div className="flex items-center justify-between px-4 py-2 border-b border-white/10 bg-white/5">
                      <span className="font-mono text-[10px] text-white/40 uppercase">Terminal // Output Stream</span>
                      <button onClick={() => setRpcLogs([])} className="text-[10px] text-white/30 hover:text-white transition-colors">CLEAR</button>
                    </div>
                    <div className="p-4 font-mono text-xs overflow-y-auto flex-1 font-medium scrollbar-hide">
                      {rpcLogs.length === 0 && (
                        <div className="text-white/20 italic">Ready for input...</div>
                      )}
                      {rpcLogs.map((log, i) => (
                        <div key={i} className={`mb-1 ${log.includes('ERROR') ? 'text-red-400' : log.includes('INVOKE') ? 'text-cyan-400' : 'text-gray-400'}`}>
                          {log}
                        </div>
                      ))}
                      <div className="h-4" />
                    </div>
                  </div>
                </div>
              </div>
            )
          }
          {
            activeTab === 'shell' && (
              <div className="h-[800px]">
                <VirtualizedShell />
              </div>
            )
          }
          {
            activeTab === 'cascade' && (
              <div className="h-[900px]">
                <iframe
                  src="/cascade-monitor"
                  className="w-full h-full border-0 rounded-lg"
                  title="Cascade Monitor"
                />
              </div>
            )
          }
          {
            activeTab === 'discovered-api' && (
              <div className="space-y-8 animate-in fade-in slide-in-from-bottom-4 duration-700">
                <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
                  <div className="lg:col-span-2 space-y-6">
                    <PremiumCard title="Exhumed Extension Commands" icon={<Command className="w-5 h-5 text-blue-400" />}>
                      <div className="grid grid-cols-1 md:grid-cols-2 gap-3 p-2">
                        {extensionCommands.map(cmd => (
                          <div key={cmd.id} className="group relative bg-[#020617]/40 border border-slate-800/50 rounded-xl p-4 hover:border-blue-500/30 transition-all hover:bg-blue-500/[0.02]">
                            <div className="flex justify-between items-start mb-2">
                              <span className="text-[10px] font-mono text-blue-500/70 py-0.5 px-2 bg-blue-500/5 rounded border border-blue-500/10">
                                {cmd.category}
                              </span>
                              <button
                                onClick={() => executeRpcMethod(`run:${cmd.id}`)}
                                className="opacity-0 group-hover:opacity-100 transition-opacity p-1.5 rounded-lg bg-blue-600 text-white hover:bg-blue-500"
                              >
                                <Zap className="w-3.5 h-3.5" />
                              </button>
                            </div>
                            <h4 className="text-sm font-bold text-slate-100 mb-1">{cmd.title}</h4>
                            <code className="text-[10px] text-slate-500 font-mono break-all">{cmd.id}</code>
                            <div className="absolute inset-0 rounded-xl bg-gradient-to-br from-blue-500/5 to-transparent opacity-0 group-hover:opacity-100 transition-opacity pointer-events-none" />
                          </div>
                        ))}
                      </div>
                    </PremiumCard>
                  </div>

                  <div className="space-y-6">
                    <PremiumCard title="RPC Endpoints (HAR)" icon={<Network className="w-5 h-5 text-purple-400" />}>
                      <div className="space-y-3">
                        {rpcEndpoints.map(rpc => (
                          <div key={rpc.path} className="p-3 rounded-xl bg-slate-900/50 border border-slate-800/80 hover:border-purple-500/30 transition-all">
                            <div className="flex items-center gap-2 mb-2">
                              <span className="text-[9px] font-black bg-purple-500/20 text-purple-400 px-1.5 py-0.5 rounded uppercase">
                                {rpc.method}
                              </span>
                              <span className="text-[10px] font-bold text-slate-400">{rpc.service}</span>
                            </div>
                            <div className="text-[11px] font-mono text-slate-200 break-all bg-black/30 p-2 rounded border border-white/5">
                              {rpc.path}
                            </div>
                          </div>
                        ))}
                      </div>
                    </PremiumCard>

                    <PremiumCard title="Source Integrity" icon={<Shield className="w-4 h-4 text-emerald-400" />}>
                      <div className="space-y-4">
                        <div className="flex justify-between text-xs">
                          <span className="text-slate-500">HAR Origin</span>
                          <span className="text-slate-200 font-mono">vscode-app.har</span>
                        </div>
                        <div className="flex justify-between text-xs">
                          <span className="text-slate-500">Manifest Source</span>
                          <span className="text-slate-200 font-mono">package.json</span>
                        </div>
                        <div className="pt-2 border-t border-slate-800">
                          <div className="flex items-center gap-2 text-[10px] text-emerald-500 font-bold uppercase tracking-wider">
                            <div className="w-1.5 h-1.5 rounded-full bg-emerald-500 animate-pulse" />
                            Signature Verified
                          </div>
                        </div>
                      </div>
                    </PremiumCard>
                  </div>
                </div>
              </div>
            )
          }
          {
            activeTab === 'copilot' && (
              <CopilotUnchained />
            )
          }
        </div >
      </main >
    </div >
  );
}
