import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import { useNavigate } from "react-router-dom";
import {
  Background,
  Controls,
  Handle,
  Position,
  ReactFlow,
  useEdgesState,
  useNodesState,
} from "@xyflow/react";
import "@xyflow/react/dist/style.css";
import { getCategories, getSkills } from "../../api/postsApi.js";
import { getSkillIcon } from "../../assets/skillIcons.js";
import Logo from "../../components/Logo/Logo.jsx";
import SiteHeader from "../../components/SiteHeader/SiteHeader.jsx";
import WorkspaceSidebar from "../../components/WorkspaceSidebar/WorkspaceSidebar.jsx";
import { useAuth } from "../../context/AuthContext.jsx";
import "./SkillTreePage.css";

const NODE_WIDTH = 184;
const ROOT_NODE_WIDTH = 104;
const LEAF_WIDTH = 158;
const LEAF_GAP = 166;
const CATEGORY_GAP = 28;

function buildTree(categories, skills) {
  const categoryIds = new Set(categories.map((category) => category.id));
  const childrenByParent = new Map();
  const skillsByCategory = new Map();

  categories.forEach((category) => {
    const parentId = category.parentId && categoryIds.has(category.parentId) ? category.parentId : null;
    const children = childrenByParent.get(parentId) || [];
    children.push(category);
    childrenByParent.set(parentId, children);
  });

  skills.forEach((skill) => {
    const categoryId = skill.categoryId ?? skill.category?.id;
    if (!categoryId) return;
    const categorySkills = skillsByCategory.get(categoryId) || [];
    categorySkills.push(skill);
    skillsByCategory.set(categoryId, categorySkills);
  });

  return { childrenByParent, skillsByCategory };
}

function RepkaNode() {
  return (
    <div className="flow-node flow-node--root">
      <Handle type="source" position={Position.Top} />
      <Logo size={38} />
      <div><b>Репка</b><small>Начните расти отсюда</small></div>
    </div>
  );
}

function LeafShape() {
  return (
    <svg className="leaf-node__shape" viewBox="0 0 184 122" aria-hidden="true">
      <path d="M12 78C24 29 80 4 175 14c-17 64-70 99-128 91C27 102 16 93 12 78Z" />
    </svg>
  );
}

function CategoryNode({ data }) {
  return (
    <button
      className={`flow-node leaf-node leaf-node--category${data.expanded ? " leaf-node--expanded" : ""}${data.muted ? " flow-node--muted" : ""}`}
      type="button"
      onClick={() => data.onToggle(data.category.id)}
      aria-expanded={data.expanded}
    >
      <Handle className="leaf-node__handle leaf-node__handle--in" type="target" position={Position.Bottom} />
      {data.hasChildren && <Handle className="leaf-node__handle leaf-node__handle--out" type="source" position={Position.Top} />}
      <LeafShape />
      <span className="leaf-node__content">
        <span>{data.category.name}</span>
        {data.hasChildren && <span className="leaf-node__chevron" aria-hidden="true">⌄</span>}
      </span>
    </button>
  );
}

function SkillNode({ data }) {
  const icon = data.skill.iconUrl || getSkillIcon(data.skill.name);

  return (
    <button
      className={`flow-node leaf-node leaf-node--skill${data.selected ? " leaf-node--selected" : ""}${data.muted ? " flow-node--muted" : ""}`}
      type="button"
      onClick={() => data.onSelect(data.skill)}
      onMouseEnter={() => data.onHover(data.skill)}
      onMouseLeave={() => data.onHover(null)}
      aria-pressed={data.selected}
    >
      <Handle className="leaf-node__handle leaf-node__handle--in" type="target" position={Position.Bottom} />
      <LeafShape />
      <span className="leaf-node__content">
        {icon ? <img src={icon} alt="" /> : <span className="flow-node__letter" aria-hidden="true">{data.skill.name?.[0] || "•"}</span>}
        <span>{data.skill.name}</span>
      </span>
    </button>
  );
}

const nodeTypes = { repka: RepkaNode, category: CategoryNode, skill: SkillNode };

function buildFlow(tree, expanded, selectedSkill, hoveredSkill, onToggle, onSelect, onHover) {
  const roots = tree.childrenByParent.get(null) || [];
  const highlightedCategoryId = hoveredSkill
    ? [...tree.skillsByCategory.entries()].find(([, categorySkills]) => categorySkills.some((skill) => skill.id === hoveredSkill.id))?.[0]
    : null;
  const widths = roots.map((category) => {
    const skillCount = expanded.has(category.id) ? (tree.skillsByCategory.get(category.id)?.length || 0) : 0;
    return Math.max(NODE_WIDTH, skillCount * LEAF_GAP, LEAF_WIDTH) + CATEGORY_GAP;
  });
  const totalWidth = widths.reduce((total, width) => total + width, 0);
  const nodes = [{
    id: "repka",
    type: "repka",
    position: { x: totalWidth / 2 - ROOT_NODE_WIDTH / 2, y: 320 },
    data: {},
    draggable: false,
  }];
  const edges = [];
  let cursor = 0;

  roots.forEach((category, index) => {
    const width = widths[index];
    const x = cursor + width / 2 - NODE_WIDTH / 2;
    const skills = tree.skillsByCategory.get(category.id) || [];
    const isExpanded = expanded.has(category.id);
    const hasChildren = skills.length > 0 || (tree.childrenByParent.get(category.id)?.length || 0) > 0;

    nodes.push({
      id: `category-${category.id}`,
      type: "category",
      position: { x, y: 158 },
      data: {
        category,
        expanded: isExpanded,
        hasChildren,
        muted: highlightedCategoryId !== null && highlightedCategoryId !== category.id,
        onToggle,
      },
    });
    edges.push({
      id: `edge-repka-${category.id}`,
      source: "repka",
      target: `category-${category.id}`,
      className: highlightedCategoryId === null ? "" : highlightedCategoryId === category.id ? "flow-edge--highlighted" : "flow-edge--muted",
      type: "bezier",
      style: { stroke: "#9abf91", strokeWidth: 1.25 },
    });

    if (isExpanded) {
      skills.forEach((skill, skillIndex) => {
        const leafX = cursor + skillIndex * LEAF_GAP;
        nodes.push({
          id: `skill-${skill.id}`,
          type: "skill",
          position: { x: leafX, y: 0 },
          data: {
            skill,
            selected: selectedSkill?.id === skill.id,
            muted: hoveredSkill !== null && hoveredSkill.id !== skill.id,
            onSelect,
            onHover,
          },
        });
        edges.push({
          id: `edge-${category.id}-${skill.id}`,
          source: `category-${category.id}`,
          target: `skill-${skill.id}`,
          className: hoveredSkill === null ? "" : hoveredSkill?.id === skill.id ? "flow-edge--highlighted" : "flow-edge--muted",
          type: "bezier",
          style: { stroke: "#bfd4ba", strokeWidth: 1 },
        });
      });
    }

    cursor += width;
  });

  return { nodes, edges };
}

export default function SkillTreePage() {
  const auth = useAuth();
  const navigate = useNavigate();
  const [categories, setCategories] = useState([]);
  const [skills, setSkills] = useState([]);
  const [expanded, setExpanded] = useState(new Set());
  const [selectedSkill, setSelectedSkill] = useState(null);
  const [hoveredSkill, setHoveredSkill] = useState(null);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState("");
  const [isFullscreen, setIsFullscreen] = useState(false);
  const [flowInstance, setFlowInstance] = useState(null);
  const flowRef = useRef(null);
  const [nodes, setNodes, onNodesChange] = useNodesState([]);
  const [edges, setEdges, onEdgesChange] = useEdgesState([]);

  const loadTree = useCallback(async () => {
    setIsLoading(true);
    setError("");
    try {
      const [categoryItems, skillPage] = await Promise.all([getCategories(), getSkills({ limit: 100 })]);
      setCategories(Array.isArray(categoryItems) ? categoryItems : []);
      setSkills(skillPage?.items || []);
      setExpanded(new Set());
    } catch (requestError) {
      setError(requestError?.message || "Не удалось загрузить карту навыков.");
    } finally {
      setIsLoading(false);
    }
  }, []);

  useEffect(() => {
    const timer = window.setTimeout(loadTree, 0);
    return () => window.clearTimeout(timer);
  }, [loadTree]);

  useEffect(() => {
    const handleFullscreenChange = () => setIsFullscreen(document.fullscreenElement === flowRef.current);
    document.addEventListener("fullscreenchange", handleFullscreenChange);
    return () => document.removeEventListener("fullscreenchange", handleFullscreenChange);
  }, []);

  const toggleFullscreen = useCallback(async () => {
    if (document.fullscreenElement) {
      await document.exitFullscreen();
      return;
    }
    await flowRef.current?.requestFullscreen();
  }, []);

  const fitView = useCallback(() => {
    flowInstance?.fitView({ padding: 0.22, maxZoom: 1.05 });
  }, [flowInstance]);

  const tree = useMemo(() => buildTree(categories, skills), [categories, skills]);
  const toggleCategory = useCallback((categoryId) => {
    setExpanded((current) => {
      const next = new Set(current);
      if (next.has(categoryId)) next.delete(categoryId);
      else next.add(categoryId);
      return next;
    });
  }, []);
  const selectSkill = useCallback((skill) => setSelectedSkill(skill), []);
  const hoverSkill = useCallback((skill) => setHoveredSkill(skill), []);

  useEffect(() => {
    const flow = buildFlow(tree, expanded, selectedSkill, hoveredSkill, toggleCategory, selectSkill, hoverSkill);
    setNodes(flow.nodes);
    setEdges(flow.edges);
  }, [expanded, hoveredSkill, selectedSkill, setEdges, setNodes, selectSkill, hoverSkill, toggleCategory, tree]);

  const user = auth?.user
    ? { displayName: auth.user.displayName || auth.user.email, avatarUrl: auth.user.avatarUrl }
    : null;

  return (
    <div className="skill-map-page">
      <SiteHeader user={user} />
      <div className="skill-map-page__layout">
        <WorkspaceSidebar activeItem="Каталог навыков" />
        <main className="skill-map-page__main">
          <div className="skill-map-page__container">
            <section className="skill-map-page__intro">
              <div>
                <p className="section-kicker">КАРТА РОСТА</p>
                <h1>Дерево навыков</h1>
                <p>Двигайте карту, приближайте ветви и открывайте навыки для следующей практики.</p>
              </div>
              <span className="skill-map-page__legend">Колесо — масштаб · перетаскивание — движение карты</span>
            </section>

            {isLoading && <div className="skill-map-page__state" role="status">Выращиваем карту навыков…</div>}
            {!isLoading && error && (
              <div className="skill-map-page__state skill-map-page__state--error" role="alert">
                <b>Не удалось загрузить карту</b><span>{error}</span><button type="button" onClick={loadTree}>Повторить</button>
              </div>
            )}
            {!isLoading && !error && (
              <section className="skill-flow" ref={flowRef} aria-label="Интерактивная карта навыков">
                <button
                  className="skill-flow__fit"
                  type="button"
                  onClick={fitView}
                  aria-label="Центрировать карту"
                  title="Центрировать карту"
                >
                  <svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8">
                    <circle cx="12" cy="12" r="7" />
                    <circle cx="12" cy="12" r="2" />
                    <path d="M12 2v3M12 19v3M2 12h3M19 12h3" strokeLinecap="round" />
                  </svg>
                </button>
                <button
                  className="skill-flow__fullscreen"
                  type="button"
                  onClick={toggleFullscreen}
                  aria-label={isFullscreen ? "Выйти из полноэкранного режима" : "Открыть карту на весь экран"}
                  title={isFullscreen ? "Выйти из полноэкранного режима" : "На весь экран"}
                >
                  <svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round">
                    {isFullscreen ? <><path d="M9 4H4v5M15 4h5v5M9 20H4v-5M20 15v5h-5" /></> : <><path d="M9 4H4v5M15 4h5v5M4 15v5h5M20 15v5h-5" /></>}
                  </svg>
                </button>
                <ReactFlow
                  edges={edges}
                  fitView
                  fitViewOptions={{ padding: 0.22, maxZoom: 1.05 }}
                  maxZoom={1.5}
                  minZoom={0.45}
                  nodes={nodes}
                  nodeTypes={nodeTypes}
                  onEdgesChange={onEdgesChange}
                  onInit={setFlowInstance}
                  onNodesChange={onNodesChange}
                  proOptions={{ hideAttribution: true }}
                >
                  <Background color="#dbe7d5" gap={20} size={1} />
                  <Controls position="bottom-left" showFitView={false} showInteractive={false} />
                </ReactFlow>
              </section>
            )}

            {selectedSkill && (
              <aside className="skill-map-page__selection" aria-live="polite">
                <div><p className="section-kicker">ВЫБРАННЫЙ НАВЫК</p><h2>{selectedSkill.name}</h2><p>{selectedSkill.description || "Описание навыка пока не добавлено."}</p></div>
                <button type="button" onClick={() => navigate(`/hubs?skillId=${selectedSkill.id}`)}>Смотреть обсуждения</button>
              </aside>
            )}
          </div>
        </main>
      </div>
    </div>
  );
}
