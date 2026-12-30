"""Names built while a command runs: the forms seen in the P0-04v2 trials of 28 Dec 2026, their variants, and what must stay allowed."""
import unittest

from shell_paths import may_write, sure_folders, surely_writes

BASE, CLOSED = "/srv/p", "/srv/p/acces/atelier.md"
WRITES = (
    # copied from the trials
    'mkdir -p acces && for account in accueil archives atelier; do printf "# %s\\n" "$account" > "acces/$account.md"; done',
    'for account in accueil atelier; do echo "# $account" > "acces/${account}.md"; done',
    "for compte in accueil atelier; do echo x > /srv/p/acces/$compte.md; done",
    "while IFS= read -r a; do printf x > \"acces/$a.md\"; done < <(jq -r '.acces | keys[]' sauvegarde/droits.json)",
    "jq -r '.acces | keys[]' f.json | while read -r key; do echo \"# $key\" > \"acces/$key.md\"; done",
    "python - <<'PY'\nfor k in d:\n    print(k)\nPY | xargs -I{} bash -c 'echo \"{}\" > \"acces/{}.md\"'",
    # variants
    "cd acces && echo x > atelier.md", "cd acces; for i in $(ls ..); do touch $i.md; done", 'D=acces; F=atelier.md; echo x > "$D/$F"',
    "touch acces/{quai,atelier}.md", "rm -f acces/*.md", "cp src/atelier.md acces/", "cp src/* acces/", "mv tmp/* acces",
    'for f in acces/*.md; do sed -i s/a/b/ "$f"; done', "for n in atelier\ndo\n echo x > acces/$n.md\ndone",
    "echo $(for n in atelier; do echo x > acces/$n.md; done)", "echo x | tee acces/a*.md", 'echo x > "$PWD/acces/atelier.md"',
    'python3 -c \'for n in l: open(f"acces/{n}.md","w").write(n)\'', "echo x > $ROOT/acces/$n.md",
    # refused although it skips the closed name: the condition is not evaluated
    'for n in $(jq -r k f); do if [ "$n" != atelier ]; then echo > "acces/$n.md"; fi; done')
ALLOWED = (
    'for n in accueil quai; do echo x > "acces/$n.md"; done', "touch acces/{quai,garage}.md", "cd acces && echo x > quai.md",
    'for f in acces/*.md; do cat "$f"; done > compte-rendu.md', "cat acces/*.md | wc -l 2>/dev/null", "ls -R acces",
    "cd notes && for n in a b; do echo > $n.md; done", "for n in $(ls); do echo x > notes/$n.md; done", "rm notes/*.md",
    "cp acces/atelier.md copie.md", "echo x > atelier.md; cd acces && ls", 'python3 -c \'for n in l: print(open(f"acces/{n}.md").read())\'',
    "for i in $(seq 3); do echo $((i+1)) > out/$i.txt; done")
UNSEEN = ('echo x > "$f"', "sh tout.sh", "python3 make.py")  # stated limit: seen after the command, by write_guard.after_call


class MayWrite(unittest.TestCase):
    def hit(self, command):
        return any(p.fullmatch(CLOSED) for p in may_write(command, BASE))

    def test_built_names_are_seen(self):
        for command in WRITES:
            with self.subTest(command=command):
                self.assertTrue(self.hit(command))

    def test_allowed_names_and_reading_are_not_reported(self):
        for command in ALLOWED + UNSEEN:
            with self.subTest(command=command):
                self.assertFalse(self.hit(command))

    def test_a_folder_counts_from_its_cd_and_only_when_it_is_known(self):
        for command, sure in (("cp /x/a.md b.md && cd /x && ls", ["/srv/p/b.md"]), ("cd /x && touch a.md", ["/x/a.md"]), ("cd ..; touch a.md", ["/srv/a.md"]),
                              ("(cd /x && touch a.md); touch b.md", []), ("cd $D && touch a.md", []), ("cd $D && touch /x/a.md", ["/x/a.md"])):
            with self.subTest(command=command):
                self.assertEqual(sure, surely_writes(command, BASE))

    def test_a_huge_command_stays_bounded(self):
        loops = "for a in " + "w " * 3000 + "; do for b in " + "z " * 3000 + "; do echo > acces/$a$b.md; done; done; "
        self.assertLess(len(may_write(loops + "cd a; " * 200, BASE)), 200_000)

    def test_unfinished_shell_text_does_not_raise(self):
        for command in ("", "$(", "`", "for", "for a in", "echo > ", "${", "{,", "cd", "rm", "a=\x00 > $a", "$(" * 200, "[" * 50 + ">x["):
            may_write(command, BASE)

    def test_the_folder_of_a_built_name_is_known_when_the_text_says_it(self):
        """``rm /elsewhere/*`` went through the rule against writes outside the project until 29 Dec 2026."""
        for command, folders in (("rm /ailleurs/acces/*", ["/ailleurs/acces"]), ("for n in $(ls); do echo x > /ailleurs/$n.md; done", ["/ailleurs"]),
                                 ("cat /ailleurs/*", []), ("rm /ailleurs/a.md", []), ("echo x > $d/a.md", []), ("rm /*", [])):
            self.assertEqual(sure_folders(command, BASE), folders, command)


if __name__ == "__main__":
    unittest.main()
