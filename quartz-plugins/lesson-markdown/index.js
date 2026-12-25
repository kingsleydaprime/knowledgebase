/**
 * Lesson markdown: a Quartz transformer for two things the vault writes that Quartz can't read.
 * See README.md, and fixes.js for the rules.
 */
import { pictureFromTop, splitMathFences } from "./fixes.js";

function visitImages(node, change) {
  if (node.type === "image") change(node);
  for (const child of node.children ?? []) visitImages(child, change);
}

export const LessonMarkdown = () => ({
  name: "LessonMarkdown",
  textTransform(_ctx, source) {
    return splitMathFences(source);
  },
  markdownPlugins() {
    return [
      () => (tree, file) => {
        const page = file.data.relativePath;
        if (!page) return;
        visitImages(tree, (image) => {
          image.url = pictureFromTop(image.url, page);
        });
      },
    ];
  },
});

export default LessonMarkdown;
