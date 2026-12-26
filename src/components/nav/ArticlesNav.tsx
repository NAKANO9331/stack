'use client';

import React from 'react';
import { useRouter } from 'next/navigation';
import { Box, Tooltip, Typography } from '@mui/material';
import { SimpleTreeView } from '@mui/x-tree-view/SimpleTreeView';
import { TreeItem } from '@mui/x-tree-view/TreeItem';
import { ExpandMore, ChevronRight } from '@mui/icons-material';
import type { ArticleNode } from '@/lib/articles';
import { useLayout } from '@/contexts/LayoutContext';

/** 文章模組的次級導覽：文章資料夾樹（資料夾只展開、文章才跳轉） */
export default function ArticlesNav({ articleTree, onNavigate }: { articleTree: ArticleNode[]; onNavigate?: () => void }) {
  const router = useRouter();
  const { expandedItems, setExpandedItems } = useLayout();

  const render = (nodes: ArticleNode[]): React.ReactNode =>
    nodes.map((node, index) => {
      const hasChildren = !!node.children && node.children.length > 0;
      const id = hasChildren ? `folder-${node.path || index}` : `article-${node.path || `item-${index}`}`;
      return (
        <TreeItem
          key={id}
          itemId={id}
          label={
            <Tooltip title={node.title} placement="right" arrow enterDelay={600}>
              <Box
                sx={{ display: 'flex', alignItems: 'center', py: 0.5, gap: 0.5 }}
                onClick={() => {
                  if (hasChildren || !node.path) return;
                  router.push(node.path);
                  onNavigate?.();
                }}
              >
                <Typography
                  variant="body2"
                  sx={{
                    flexGrow: 1,
                    overflow: 'hidden',
                    textOverflow: 'ellipsis',
                    whiteSpace: 'nowrap',
                    cursor: hasChildren ? 'default' : 'pointer',
                    '&:hover': { color: hasChildren ? 'inherit' : 'primary.main' },
                  }}
                >
                  {node.title}
                </Typography>
              </Box>
            </Tooltip>
          }
        >
          {hasChildren && render(node.children!)}
        </TreeItem>
      );
    });

  return (
    <SimpleTreeView
      aria-label="文章導覽"
      expandedItems={expandedItems}
      onExpandedItemsChange={(_e, ids) => setExpandedItems(ids)}
      slots={{ expandIcon: ChevronRight, collapseIcon: ExpandMore }}
      sx={{ py: 1 }}
    >
      {render(articleTree)}
    </SimpleTreeView>
  );
}
